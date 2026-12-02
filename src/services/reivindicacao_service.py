"""Regras de Reivindicacao: solicitar, analisar (gera Atendimento) e acompanhar.

As regras de disponibilidade ficam aqui, e não só nos seletores da tela:
objeto devolvido/em devolução não recebe nova reivindicação, e a perda
vinculada precisa pertencer ao solicitante e ainda não estar resolvida.
"""

from database import conexao
from models.atendimento import Atendimento
from models.reivindicacao import Reivindicacao
from repositories import (
    atendimento_repository,
    devolucao_repository,
    encontro_repository,
    objeto_repository,
    perda_repository,
)
from repositories import reivindicacao_repository as repositorio
from services.comum import (
    exigir,
    obrigatorio,
    opcional,
    salvar_alteracao,
    texto,
    validar_id,
)

NAO_ENCONTRADO = "Nenhuma reivindicação encontrada com esse ID."

PENDENTE = "Pendente"
APROVADA = "Aprovada"
RECUSADA = "Recusada"
DEVOLVIDO = "Devolvido"
EM_DEVOLUCAO = "Em devolução"
PERDA_EM_ABERTO = "Perda em aberto"


def validar_objeto_para_reivindicacao(id_registro):
    """Barra reivindicação de objeto devolvido ou já em processo de devolução."""
    id_validado = validar_id(id_registro, "ID do registro de encontro")
    encontro = encontro_repository.buscar_por_id(id_validado)
    if encontro is None:
        raise ValueError("Nenhum encontro encontrado com esse ID.")
    objeto = objeto_repository.buscar_por_id(encontro.id_objeto)
    if objeto is None:
        raise ValueError("O objeto deste encontro não foi encontrado.")
    if DEVOLVIDO in (encontro.status, objeto.status):
        raise ValueError(
            "Este objeto já foi devolvido e não pode receber novas reivindicações."
        )
    if EM_DEVOLUCAO in (encontro.status, objeto.status):
        raise ValueError(
            "Este objeto está em processo de devolução e não pode receber "
            "novas reivindicações."
        )
    if repositorio.listar(
        id_registro=id_validado, status_analise=APROVADA
    ):
        raise ValueError(
            "Já existe uma reivindicação aprovada para este objeto."
        )
    return encontro, objeto


def validar_perda_vinculada(id_perda, id_usuario, _permitir_resolvida=False):
    """Exige que a perda pertença ao solicitante e esteja ativa."""
    if not id_perda:
        return None
    id_validado = validar_id(id_perda, "ID da perda vinculada")
    perda = perda_repository.buscar_por_id(id_validado)
    if perda is None:
        raise ValueError("Nenhuma perda encontrada com esse ID.")
    if perda.id_usuario != id_usuario:
        raise ValueError("A perda vinculada deve pertencer ao solicitante.")
    if perda.status != PERDA_EM_ABERTO:
        raise ValueError(
            "A perda vinculada deve estar em aberto e pertencer ao solicitante."
        )
    objeto = objeto_repository.buscar_por_id(perda.id_objeto)
    if objeto is not None and objeto.status in (DEVOLVIDO, EM_DEVOLUCAO):
        raise ValueError("A perda vinculada já está em processo de devolução.")
    return perda


def listar_encontros_disponiveis():
    """Encontros ainda não devolvidos e sem reivindicação aprovada."""
    aprovados = {
        item.id_registro
        for item in repositorio.listar(status_analise=APROVADA)
    }
    disponiveis = []
    for registro in encontro_repository.listar():
        if registro.id_registro in aprovados:
            continue
        try:
            validar_objeto_para_reivindicacao(registro.id_registro)
        except ValueError:
            continue
        objeto = objeto_repository.buscar_por_id(registro.id_objeto)
        if objeto is not None:
            disponiveis.append((registro, objeto))
    return disponiveis


def listar_perdas_disponiveis(id_usuario=None):
    """Perdas do solicitante que ainda não foram solucionadas."""
    if not id_usuario:
        return []
    id_validado = validar_id(id_usuario, "ID do usuário reclamante")
    disponiveis = []
    for perda in perda_repository.listar(id_usuario=id_validado):
        if perda.status != PERDA_EM_ABERTO:
            continue
        objeto = objeto_repository.buscar_por_id(perda.id_objeto)
        if objeto is not None and objeto.status in (DEVOLVIDO, EM_DEVOLUCAO):
            continue
        disponiveis.append(perda)
    return disponiveis


def listar_pendentes():
    """Reivindicações aguardando análise."""
    return repositorio.listar(status_analise=PENDENTE)


def listar_aprovadas_sem_devolucao():
    """Reivindicações aprovadas que ainda não geraram uma devolução."""
    devolvidas = {
        devolucao.id_reivindicacao for devolucao in devolucao_repository.listar()
    }
    return [
        item
        for item in repositorio.listar(status_analise=APROVADA)
        if item.id_reivindicacao not in devolvidas
    ]


def listar_todas():
    """Histórico completo, independentemente do status da análise."""
    return repositorio.listar()


def solicitar(dados):
    """Cria a reivindicação com status 'Pendente'. A perda vinculada é opcional."""
    id_usuario = validar_id(
        dados.get("id_usuario_reclamante"), "ID do usuário reclamante"
    )
    id_registro = validar_id(dados.get("id_registro"), "ID do registro de encontro")
    id_perda = texto(dados, "id_perda")
    id_perda_validado = (
        validar_id(id_perda, "ID da perda vinculada") if id_perda else None
    )

    validar_objeto_para_reivindicacao(id_registro)
    validar_perda_vinculada(id_perda_validado, id_usuario)

    reivindicacao = Reivindicacao(
        id_registro=id_registro,
        id_usuario_reclamante=id_usuario,
        id_perda=id_perda_validado,
        descricao_comprovacao=obrigatorio(
            texto(dados, "descricao_comprovacao"), "Descrição da comprovação", 65535
        ),
        status_analise=PENDENTE,
    )
    return repositorio.inserir(reivindicacao)


def buscar(id_reivindicacao):
    id_validado = validar_id(id_reivindicacao, "ID da reivindicação")
    return exigir(repositorio.buscar_por_id(id_validado), NAO_ENCONTRADO)


def listar(status_analise=""):
    return repositorio.listar(status_analise=str(status_analise or "").strip())


def analisar(id_reivindicacao, id_funcionario, aprovada, observacao=""):
    """Aprova ou recusa a reivindicação em uma única transação.

    Só 'Pendente' pode ser analisada. A aprovação coloca encontro e objeto em
    'Em devolução'; a recusa mantém o objeto como está. Atendimento, status da
    reivindicação e status do objeto são confirmados juntos. Devolve o id do
    atendimento.
    """
    id_validado = validar_id(id_reivindicacao, "ID da reivindicação")
    reivindicacao = exigir(repositorio.buscar_por_id(id_validado), NAO_ENCONTRADO)
    if reivindicacao.status_analise != PENDENTE:
        raise ValueError(
            f"Esta reivindicação já foi analisada ({reivindicacao.status_analise})."
        )

    # Checagem rápida fora da transação; dentro dela as linhas são bloqueadas
    # e as regras são repetidas antes de qualquer gravação.
    validar_objeto_para_reivindicacao(reivindicacao.id_registro)
    id_funcionario_validado = validar_id(id_funcionario, "ID do funcionário")
    observacao_validada = opcional(
        str(observacao or "").strip(), "Observação", 65535
    )
    resultado = APROVADA if aprovada else RECUSADA

    with conexao.transacao() as conn:
        atual = repositorio.buscar_para_atualizar(id_validado, conn=conn)
        if atual is None or atual.status_analise != PENDENTE:
            raise ValueError("Esta reivindicação já foi analisada.")

        if aprovada:
            encontro = encontro_repository.buscar_para_atualizar(
                atual.id_registro, conn=conn
            )
            if encontro is None:
                raise ValueError("O encontro desta reivindicação não foi encontrado.")
            objeto = objeto_repository.buscar_para_atualizar(
                encontro.id_objeto, conn=conn
            )
            if objeto is None:
                raise ValueError("O objeto desta reivindicação não foi encontrado.")
            if DEVOLVIDO in (encontro.status, objeto.status):
                raise ValueError(
                    "Este objeto já foi devolvido e não pode receber novas "
                    "reivindicações."
                )
            if EM_DEVOLUCAO in (encontro.status, objeto.status):
                raise ValueError(
                    "Este objeto está em processo de devolução e não pode "
                    "receber novas reivindicações."
                )
            outras_aprovadas = [
                item
                for item in repositorio.listar(
                    id_registro=atual.id_registro,
                    status_analise=APROVADA,
                    conn=conn,
                )
                if item.id_reivindicacao != atual.id_reivindicacao
            ]
            if outras_aprovadas:
                raise ValueError(
                    "Já existe outra reivindicação aprovada para este objeto."
                )

        id_atendimento = atendimento_repository.inserir(
            Atendimento(
                id_reivindicacao=atual.id_reivindicacao,
                id_funcionario=id_funcionario_validado,
                resultado=resultado,
                observacao=observacao_validada,
            ),
            conn=conn,
        )
        atual.status_analise = resultado
        repositorio.atualizar(atual, conn=conn)

        if aprovada:
            encontro_repository.atualizar_status(
                conn, atual.id_registro, EM_DEVOLUCAO, id_funcionario_validado
            )
            objeto.status = EM_DEVOLUCAO
            objeto_repository.atualizar(objeto, conn=conn)
    return id_atendimento


def atualizar(id_reivindicacao, dados):
    """Edita os dados da solicitação.

    O status da análise não é alterado aqui: a mudança para Aprovada/Recusada
    continua sendo feita por analisar(), que também grava o Atendimento.
    """
    id_validado = validar_id(id_reivindicacao, "ID da reivindicação")
    atual = buscar(id_validado)
    id_usuario = validar_id(
        dados.get("id_usuario_reclamante"), "ID do usuário reclamante"
    )
    id_registro = validar_id(dados.get("id_registro"), "ID do registro de encontro")
    id_perda = texto(dados, "id_perda")
    id_perda_validado = (
        validar_id(id_perda, "ID da perda vinculada") if id_perda else None
    )

    # Só bloqueia a troca para um objeto indisponível; editar um pedido antigo
    # de um objeto já devolvido continua possível para fins de histórico.
    if id_registro != atual.id_registro:
        validar_objeto_para_reivindicacao(id_registro)
    validar_perda_vinculada(id_perda_validado, id_usuario)

    reivindicacao = Reivindicacao(
        id_reivindicacao=id_validado,
        id_registro=id_registro,
        id_usuario_reclamante=id_usuario,
        id_perda=id_perda_validado,
        data_solicitacao=atual.data_solicitacao,
        descricao_comprovacao=obrigatorio(
            texto(dados, "descricao_comprovacao"), "Descrição da comprovação", 65535
        ),
        status_analise=atual.status_analise,
    )
    return salvar_alteracao(repositorio, reivindicacao, id_validado, NAO_ENCONTRADO)


def excluir(id_reivindicacao):
    """Exclui a reivindicação; Atendimento/Devolução podem impedir (erro 1451)."""
    id_validado = validar_id(id_reivindicacao, "ID da reivindicação")
    return exigir(repositorio.excluir(id_validado), NAO_ENCONTRADO)
