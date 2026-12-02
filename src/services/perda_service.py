"""Regras do registro de objeto perdido (cria Objeto + RegistroPerda)."""

from database import conexao
from models.registro_perda import RegistroPerda
from repositories import (
    anexo_repository,
    objeto_repository,
    perda_repository as repositorio,
)
from services import objeto_service
from services import exclusao_registro_service
from services.comum import (
    a_partir_de,
    exigir,
    obrigatorio,
    opcional,
    salvar_alteracao,
    texto,
    validar_id,
)

NAO_ENCONTRADO = "Nenhum registro de perda encontrado com esse ID."


def registrar(dados):
    """Cria Objeto + RegistroPerda (+ foto opcional) numa única transação.

    O id gerado para o Objeto vira a FK do registro. Qualquer falha reverte
    tudo, sem objeto órfão. Devolve (id_objeto, id_perda).
    """
    objeto = objeto_service.montar_objeto({**dados, "status": "Perda em aberto"})
    if not dados.get("data_perda"):
        raise ValueError("Informe a data da perda.")
    perda = RegistroPerda(
        id_usuario=validar_id(dados.get("id_usuario"), "ID do usuário que perdeu"),
        id_local=validar_id(dados.get("id_local"), "ID do local"),
        data_perda=dados.get("data_perda"),
        descricao=opcional(texto(dados, "observacao"), "Observações", 65535),
    )
    anexo = (
        objeto_service.montar_anexo(dados.get("foto"))
        if dados.get("foto") is not None
        else None
    )

    with conexao.transacao() as conn:
        objeto, reaproveitado = objeto_service.preparar_objeto(objeto, conn=conn)
        if reaproveitado:
            objeto_repository.atualizar(objeto, conn=conn)
            id_objeto = objeto.id_objeto
        else:
            id_objeto = objeto_repository.inserir(objeto, conn=conn)
        perda.id_objeto = id_objeto
        id_perda = repositorio.inserir(perda, conn=conn)
        if anexo is not None:
            anexo.id_objeto = id_objeto
            anexo_repository.inserir(anexo, conn=conn)
    return id_objeto, id_perda


def listar(filtros):
    """Perdas filtradas pelo título/status do OBJETO e pela data da perda.

    Devolve pares (perda, objeto).
    """
    objetos = {
        objeto.id_objeto: objeto
        for objeto in objeto_repository.listar(
            titulo=texto(filtros, "titulo"),
            descricao=texto(filtros, "descricao"),
            status=texto(filtros, "status"),
        )
    }
    return [
        (perda, objetos[perda.id_objeto])
        for perda in repositorio.listar()
        if perda.id_objeto in objetos
        and a_partir_de(perda.data_perda, filtros.get("data_inicial"))
    ]


def buscar(id_perda):
    id_validado = validar_id(id_perda, "ID do registro de perda")
    return exigir(repositorio.buscar_por_id(id_validado), NAO_ENCONTRADO)


def atualizar(id_perda, dados):
    """Altera os dados da perda. O objeto vinculado e a data de registro não mudam."""
    id_validado = validar_id(id_perda, "ID do registro de perda")
    atual = repositorio.buscar_por_id(id_validado)
    if atual is None:
        raise ValueError(NAO_ENCONTRADO)

    descricao = texto(dados, "observacao") or texto(dados, "descricao")
    perda = RegistroPerda(
        id_perda=id_validado,
        id_objeto=atual.id_objeto,
        id_usuario=validar_id(dados.get("id_usuario"), "ID do usuário que perdeu"),
        id_local=validar_id(dados.get("id_local"), "ID do local"),
        data_perda=dados.get("data_perda") or atual.data_perda,
        descricao=opcional(descricao, "Observações", 65535),
        status=obrigatorio(texto(dados, "status"), "Status", 30),
    )
    return salvar_alteracao(repositorio, perda, id_validado, NAO_ENCONTRADO)


def excluir(id_perda):
    """Exclui perda, objeto e anexos numa transação, se não houver dependências."""
    return exclusao_registro_service.excluir_perda(id_perda)
