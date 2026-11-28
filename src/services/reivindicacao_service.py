"""Regras de Reivindicacao: solicitar, analisar (gera Atendimento) e acompanhar."""

from models.atendimento import Atendimento
from models.reivindicacao import Reivindicacao
from repositories import atendimento_repository, reivindicacao_repository as repositorio
from services.comum import exigir, obrigatorio, opcional, texto, validar_id

NAO_ENCONTRADO = "Nenhuma reivindicação encontrada com esse ID."


def solicitar(dados):
    """Cria a reivindicação com status 'Pendente'. A perda vinculada é opcional."""
    id_perda = texto(dados, "id_perda")
    reivindicacao = Reivindicacao(
        id_registro=validar_id(dados.get("id_registro"), "ID do registro de encontro"),
        id_usuario_reclamante=validar_id(
            dados.get("id_usuario_reclamante"), "ID do usuário reclamante"
        ),
        id_perda=validar_id(id_perda, "ID da perda vinculada") if id_perda else None,
        descricao_comprovacao=obrigatorio(
            texto(dados, "descricao_comprovacao"), "Descrição da comprovação", 65535
        ),
        status_analise="Pendente",
    )
    return repositorio.inserir(reivindicacao)


def buscar(id_reivindicacao):
    id_validado = validar_id(id_reivindicacao, "ID da reivindicação")
    return exigir(repositorio.buscar_por_id(id_validado), NAO_ENCONTRADO)


def listar(status_analise=""):
    return repositorio.listar(status_analise=str(status_analise or "").strip())


def analisar(id_reivindicacao, id_funcionario, aprovada, observacao=""):
    """Aprova ou recusa: grava o Atendimento e muda o status da reivindicação.

    Só reivindicações 'Pendente' podem ser analisadas. O Atendimento é gravado
    primeiro: se o funcionário não existir, a FK barra e o status não muda.
    Devolve o id do atendimento.
    """
    reivindicacao = buscar(id_reivindicacao)
    if reivindicacao.status_analise != "Pendente":
        raise ValueError(
            f"Esta reivindicação já foi analisada ({reivindicacao.status_analise})."
        )
    resultado = "Aprovada" if aprovada else "Recusada"
    id_atendimento = atendimento_repository.inserir(
        Atendimento(
            id_reivindicacao=reivindicacao.id_reivindicacao,
            id_funcionario=validar_id(id_funcionario, "ID do funcionário"),
            resultado=resultado,
            observacao=opcional(str(observacao or "").strip(), "Observação", 65535),
        )
    )
    reivindicacao.status_analise = resultado
    repositorio.atualizar(reivindicacao)
    return id_atendimento
