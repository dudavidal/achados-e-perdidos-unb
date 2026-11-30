"""Exclusão coordenada de RegistroEncontro e RegistroPerda.

 Como novos objetos só entram pelo cadastro de encontro/perda, excluir o
 registro também remove o objeto quando ele não tem outros vínculos. Tudo
 acontece numa transação única; reivindicações, atendimentos e devoluções
 bloqueiam a exclusão para preservar o histórico.
"""

from database import conexao
from repositories import (
    anexo_repository,
    encontro_repository,
    historico_status_repository,
    objeto_repository,
    perda_repository,
    reivindicacao_repository,
)
from services.comum import validar_id

ENCONTRO = "encontro"
PERDA = "perda"
ROTULOS = {ENCONTRO: "encontro", PERDA: "perda"}


def _carregar(tipo, id_registro, conn=None):
    if tipo == ENCONTRO:
        registro = encontro_repository.buscar_por_id(id_registro, conn=conn)
        if registro is None:
            raise ValueError("Nenhum encontro encontrado com esse ID.")
        reivindicacoes = reivindicacao_repository.listar(
            id_registro=id_registro, conn=conn
        )
        dependencias = reivindicacao_repository.contar_dependencias(
            id_registro=id_registro, conn=conn
        )
        outros = [
            item
            for item in encontro_repository.listar(
                id_objeto=registro.id_objeto, conn=conn
            )
            if item.id_registro != id_registro
        ] + perda_repository.listar(id_objeto=registro.id_objeto, conn=conn)
    elif tipo == PERDA:
        registro = perda_repository.buscar_por_id(id_registro, conn=conn)
        if registro is None:
            raise ValueError("Nenhuma perda encontrada com esse ID.")
        reivindicacoes = reivindicacao_repository.listar(
            id_perda=id_registro, conn=conn
        )
        dependencias = reivindicacao_repository.contar_dependencias(
            id_perda=id_registro, conn=conn
        )
        outros = encontro_repository.listar(
            id_objeto=registro.id_objeto, conn=conn
        ) + [
            item
            for item in perda_repository.listar(
                id_objeto=registro.id_objeto, conn=conn
            )
            if item.id_perda != id_registro
        ]
    else:
        raise ValueError(f"Tipo de registro não reconhecido: {tipo}.")

    # HistoricoStatus só referencia RegistroEncontro (ver schema). Por isso a
    # checagem vale para encontro; perda não tem essa coluna no MER atual.
    historico = (
        historico_status_repository.contar(registro.id_registro, conn=conn)
        if tipo == ENCONTRO
        else 0
    )
    objeto = objeto_repository.buscar_por_id(registro.id_objeto, conn=conn)
    if objeto is None:
        raise ValueError("O objeto vinculado ao registro não foi encontrado.")
    anexos = anexo_repository.listar(id_objeto=objeto.id_objeto, conn=conn)
    return {
        "registro": registro,
        "objeto": objeto,
        "reivindicacoes": reivindicacoes,
        "dependencias": dependencias,
        "historico": historico,
        "outros_vinculos": outros,
        "anexos": anexos,
    }


def _validar(contexto):
    """Bloqueia a exclusão quando existe histórico dependente do registro."""
    if contexto["reivindicacoes"]:
        raise ValueError(
            "Este registro está vinculado a uma reivindicação e não pode ser "
            "excluído para preservar o histórico."
        )
    dependencias = contexto["dependencias"]
    if dependencias["atendimentos"] or dependencias["devolucoes"]:
        partes = []
        if dependencias["atendimentos"]:
            partes.append("atendimento(s)")
        if dependencias["devolucoes"]:
            partes.append("devolução(ões)")
        raise ValueError(
            "Este registro possui " + " e ".join(partes)
            + " vinculados e não pode ser excluído."
        )
    if contexto["historico"]:
        raise ValueError(
            "Este encontro possui "
            f"{contexto['historico']} alteração(ões) de status no histórico e "
            "não pode ser excluído para preservar o registro."
        )
    if any(anexo.id_devolucao for anexo in contexto["anexos"]):
        raise ValueError(
            "Um anexo deste objeto também é comprovante de devolução; "
            "a exclusão automática foi bloqueada."
        )


def _excluir_objeto(contexto):
    """O objeto vai junto só quando não sobrar outro registro vinculado."""
    return not contexto["outros_vinculos"]


def descrever(tipo, id_registro):
    """Texto para a confirmação da interface, já validado pelo service."""
    id_validado = validar_id(id_registro, f"ID do {ROTULOS.get(tipo, 'registro')}")
    contexto = _carregar(tipo, id_validado)
    _validar(contexto)

    objeto = contexto["objeto"]
    rotulo = ROTULOS.get(tipo, "registro")
    if _excluir_objeto(contexto):
        partes = [f"registro de {rotulo} #{id_validado}", f"objeto #{objeto.id_objeto} ({objeto.titulo})"]
        if contexto["anexos"]:
            partes.append(f"{len(contexto['anexos'])} anexo(s)/foto(s)")
        return (
            "Serão excluídos: " + ", ".join(partes) + ". "
            "Os anexos do objeto serão removidos junto, pois não terão mais vínculo."
        )
    return (
        f"Será excluído apenas o registro de {rotulo} #{id_validado}. "
        f"O objeto #{objeto.id_objeto} ({objeto.titulo}) será mantido porque "
        "possui outros vínculos; seus anexos também serão mantidos."
    )


def excluir(tipo, id_registro):
    """Exclui registro, objeto e anexos numa única transação."""
    id_validado = validar_id(id_registro, f"ID do {ROTULOS.get(tipo, 'registro')}")

    with conexao.transacao() as conn:
        contexto = _carregar(tipo, id_validado, conn=conn)
        _validar(contexto)
        objeto = contexto["objeto"]
        remover_objeto = _excluir_objeto(contexto)

        if remover_objeto:
            for anexo in contexto["anexos"]:
                if not anexo_repository.excluir(anexo.id_anexo, conn=conn):
                    raise ValueError("Não foi possível excluir um anexo do objeto.")

        if tipo == ENCONTRO:
            removido = encontro_repository.excluir(id_validado, conn=conn)
        else:
            removido = perda_repository.excluir(id_validado, conn=conn)
        if not removido:
            raise ValueError("Registro não encontrado.")

        if remover_objeto and not objeto_repository.excluir(
            objeto.id_objeto, conn=conn
        ):
            raise ValueError("Não foi possível excluir o objeto vinculado.")
    return True


def descrever_encontro(id_registro):
    return descrever(ENCONTRO, id_registro)


def descrever_perda(id_perda):
    return descrever(PERDA, id_perda)


def excluir_encontro(id_registro):
    return excluir(ENCONTRO, id_registro)


def excluir_perda(id_perda):
    return excluir(PERDA, id_perda)
