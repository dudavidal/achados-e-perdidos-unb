"""Regras de Devolucao e do comprovante da devolução (Anexo)."""

from models.devolucao import Devolucao
from repositories import anexo_repository, devolucao_repository as repositorio
from repositories import encontro_repository, objeto_repository
from services import reivindicacao_service
from services.comum import exigir, opcional, salvar_alteracao, texto, validar_id
from services.objeto_service import montar_anexo

NAO_ENCONTRADO = "Nenhuma devolução encontrada com esse ID."


def registrar(dados):
    """Registra a devolução e marca o encontro e o objeto como 'Devolvido'.

    Só aceita reivindicação 'Aprovada'. Se ela já tiver devolução, o UNIQUE de
    id_reivindicacao barra (erro 1062). Devolve o id da devolução.
    PENDENTE: se o grupo criar uma procedure de devolução em sql/03_procedures.sql,
    esta função pode passar a só chamá-la.
    """
    reivindicacao = reivindicacao_service.buscar(dados.get("id_reivindicacao"))
    if reivindicacao.status_analise != "Aprovada":
        raise ValueError(
            "Só é possível devolver objetos de reivindicações aprovadas "
            f"(status atual: {reivindicacao.status_analise})."
        )
    id_devolucao = repositorio.inserir(
        Devolucao(
            id_reivindicacao=reivindicacao.id_reivindicacao,
            id_funcionario_responsavel=validar_id(
                dados.get("id_funcionario_responsavel"), "ID do funcionário responsável"
            ),
            descricao=opcional(texto(dados, "descricao"), "Descrição", 65535),
        )
    )

    # Atualiza o status nas tabelas relacionadas: RegistroEncontro e Objeto.
    encontro = encontro_repository.buscar_por_id(reivindicacao.id_registro)
    encontro.status = "Devolvido"
    encontro_repository.atualizar(encontro)
    objeto = objeto_repository.buscar_por_id(encontro.id_objeto)
    objeto.status = "Devolvido"
    objeto_repository.atualizar(objeto)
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
