"""Regras de Devolucao e do comprovante da devolução (Anexo)."""

from database import conexao
from models.devolucao import Devolucao
from repositories import anexo_repository, devolucao_repository as repositorio
from repositories import (
    encontro_repository,
    objeto_repository,
    perda_repository,
    reivindicacao_repository,
)
from services import reivindicacao_service
from services.comum import exigir, opcional, salvar_alteracao, texto, validar_id
from services.objeto_service import montar_anexo

NAO_ENCONTRADO = "Nenhuma devolução encontrada com esse ID."
DEVOLVIDO = "Devolvido"
PERDA_DEVOLVIDA = "Perda devolvida"


def validar_pode_devolver(id_reivindicacao, conn=None):
    """Valida a regra de negócio antes de qualquer gravação.

    Chamado pela tela sem ``conn`` (checagem rápida) e de novo dentro da
    transação em ``registrar()``. Com ``conn``, bloqueia com SELECT ... FOR
    UPDATE, sempre na ordem reivindicação → encontro → objeto, para serializar
    devoluções concorrentes do mesmo objeto.
    """
    id_validado = validar_id(id_reivindicacao, "ID da reivindicação")

    if conn is None:
        reivindicacao = reivindicacao_service.buscar(id_validado)
    else:
        reivindicacao = reivindicacao_repository.buscar_para_atualizar(
            id_validado, conn=conn
        )
        if reivindicacao is None:
            raise ValueError("Nenhuma reivindicação encontrada com esse ID.")

    if reivindicacao.status_analise != reivindicacao_service.APROVADA:
        raise ValueError(
            "Só é possível devolver objetos de reivindicações aprovadas "
            f"(status atual: {reivindicacao.status_analise})."
        )
    if repositorio.listar(
        id_reivindicacao=reivindicacao.id_reivindicacao, conn=conn
    ):
        raise ValueError("Esta reivindicação já possui uma devolução registrada.")

    if conn is None:
        encontro = encontro_repository.buscar_por_id(reivindicacao.id_registro)
        objeto = (
            objeto_repository.buscar_por_id(encontro.id_objeto)
            if encontro is not None
            else None
        )
    else:
        encontro = encontro_repository.buscar_para_atualizar(
            reivindicacao.id_registro, conn=conn
        )
        objeto = (
            objeto_repository.buscar_para_atualizar(encontro.id_objeto, conn=conn)
            if encontro is not None
            else None
        )

    if encontro is None:
        raise ValueError("O encontro desta reivindicação não foi encontrado.")
    if objeto is None:
        raise ValueError("O objeto desta reivindicação não foi encontrado.")
    if DEVOLVIDO in (encontro.status, objeto.status):
        raise ValueError("Este objeto já foi devolvido.")

    # Uma segunda reivindicação aprovada para o mesmo encontro não pode gerar
    # outra devolução. Dentro da transação, o FOR UPDATE acima já serializou
    # quem chegou primeiro, e esta consulta vê a devolução confirmada.
    outras = reivindicacao_repository.listar(
        id_registro=reivindicacao.id_registro, conn=conn
    )
    for outra in outras:
        if outra.id_reivindicacao != reivindicacao.id_reivindicacao and repositorio.listar(
            id_reivindicacao=outra.id_reivindicacao, conn=conn
        ):
            raise ValueError("Este objeto já possui outra devolução registrada.")
    return reivindicacao, encontro, objeto


def registrar(dados):
    """Registra a devolução e marca encontro, objeto e perda na mesma transação.

    Só aceita reivindicação 'Aprovada', sem devolução anterior e com objeto
    ainda não devolvido. As linhas de reivindicação/encontro/objeto são
    bloqueadas com FOR UPDATE e todas as validações são repetidas na transação:
    se uma FK ou uma atualização falhar, nada fica gravado.
    Devolve o id da devolução.
    """
    id_reivindicacao = validar_id(
        dados.get("id_reivindicacao"), "ID da reivindicação"
    )
    validar_pode_devolver(id_reivindicacao)
    id_responsavel = validar_id(
        dados.get("id_funcionario_responsavel"), "ID do funcionário responsável"
    )
    descricao = opcional(texto(dados, "descricao"), "Descrição", 65535)

    with conexao.transacao() as conn:
        reivindicacao, encontro, objeto = validar_pode_devolver(
            id_reivindicacao, conn=conn
        )

        id_devolucao = repositorio.inserir(
            Devolucao(
                id_reivindicacao=reivindicacao.id_reivindicacao,
                id_funcionario_responsavel=id_responsavel,
                descricao=descricao,
            ),
            conn=conn,
        )

        # O procedure troca o status e o trigger grava HistoricoStatus com o
        # funcionário responsável pela devolução.
        encontro_repository.atualizar_status(
            conn, encontro.id_registro, DEVOLVIDO, id_responsavel
        )
        objeto.status = DEVOLVIDO
        objeto_repository.atualizar(objeto, conn=conn)

        if reivindicacao.id_perda:
            perda = perda_repository.buscar_por_id(reivindicacao.id_perda, conn=conn)
            if perda is not None:
                perda.status = PERDA_DEVOLVIDA
                perda_repository.atualizar(perda, conn=conn)
    return id_devolucao


def listar():
    return repositorio.listar()


def buscar(id_devolucao):
    id_validado = validar_id(id_devolucao, "ID da devolução")
    return exigir(repositorio.buscar_por_id(id_validado), NAO_ENCONTRADO)


def atualizar(id_devolucao, dados):
    """Edita responsável e descrição. A reivindicação e a data não mudam."""
    id_validado = validar_id(id_devolucao, "ID da devolução")
    atual = repositorio.buscar_por_id(id_validado)
    if atual is None:
        raise ValueError(NAO_ENCONTRADO)

    devolucao = Devolucao(
        id_devolucao=id_validado,
        id_reivindicacao=atual.id_reivindicacao,
        id_funcionario_responsavel=validar_id(
            dados.get("id_funcionario_responsavel"), "ID do funcionário responsável"
        ),
        descricao=opcional(texto(dados, "descricao"), "Descrição", 65535),
        data_devolucao=atual.data_devolucao,
    )
    return salvar_alteracao(repositorio, devolucao, id_validado, NAO_ENCONTRADO)


def excluir(id_devolucao):
    """Exclui a devolução; anexos vinculados podem impedir (erro 1451)."""
    id_validado = validar_id(id_devolucao, "ID da devolução")
    return exigir(repositorio.excluir(id_validado), NAO_ENCONTRADO)


def anexar_comprovante(id_devolucao, arquivo):
    anexo = montar_anexo(arquivo, id_devolucao=validar_id(id_devolucao, "ID da devolução"))
    return anexo_repository.inserir(anexo)
