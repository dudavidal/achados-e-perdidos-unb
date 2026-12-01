"""Regras do registro de objeto encontrado (cria Objeto + RegistroEncontro)."""

from database import conexao
from models.registro_encontro import RegistroEncontro
from repositories import encontro_repository as repositorio
from repositories import (
    anexo_repository,
    historico_status_repository,
    objeto_repository,
)
from services import exclusao_registro_service, objeto_service
from services.comum import (
    a_partir_de,
    exigir,
    obrigatorio,
    opcional,
    texto,
    validar_id,
)

NAO_ENCONTRADO = "Nenhum registro de encontro encontrado com esse ID."


def registrar(dados):
    """Cria Objeto + RegistroEncontro (+ foto opcional) numa única transação.

    O id gerado para o Objeto vira a FK do registro. Na entrega anônima, quem
    encontrou fica NULL. Qualquer falha reverte tudo, sem objeto órfão.
    Devolve (id_objeto, id_registro).
    """
    objeto = objeto_service.montar_objeto({**dados, "status": "Encontrado"})
    id_encontrou = None
    if not dados.get("anonimo"):
        id_encontrou = validar_id(dados.get("id_usuario_encontrou"), "ID de quem encontrou")
    registro = RegistroEncontro(
        status="Encontrado",
        id_usuario_encontrou=id_encontrou,
        id_posto=validar_id(dados.get("id_posto"), "ID do posto de coleta"),
        id_funcionario_recebeu=validar_id(
            dados.get("id_funcionario_recebeu"), "ID do funcionário que recebeu"
        ),
        local_exato_encontrado=opcional(
            texto(dados, "local_exato_encontrado"), "Local exato", 150
        ),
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
        registro.id_objeto = id_objeto
        id_registro = repositorio.inserir(registro, conn=conn)
        if anexo is not None:
            anexo.id_objeto = id_objeto
            anexo_repository.inserir(anexo, conn=conn)
    return id_objeto, id_registro


def listar(filtros):
    """Encontros filtrados pelo título/status do OBJETO e pela data de entrega.

    Devolve pares (registro, objeto) para a tela mostrar o título do objeto.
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
        (registro, objetos[registro.id_objeto])
        for registro in repositorio.listar()
        if registro.id_objeto in objetos
        and a_partir_de(registro.data_hora_entrega, filtros.get("data_inicial"))
    ]


def buscar(id_registro):
    id_validado = validar_id(id_registro, "ID do registro de encontro")
    return exigir(repositorio.buscar_por_id(id_validado), NAO_ENCONTRADO)


def atualizar(id_registro, dados):
    """Altera os dados do encontro. O objeto vinculado e a data não mudam.

    A entrega pode voltar a ser anônima (usuario = NULL) ou passar a identificar
    quem encontrou. O status é validado contra o tamanho da coluna no schema.
    """
    id_validado = validar_id(id_registro, "ID do registro de encontro")
    atual = repositorio.buscar_por_id(id_validado)
    if atual is None:
        raise ValueError(NAO_ENCONTRADO)

    anonimo = dados.get("anonimo", atual.id_usuario_encontrou is None)
    if isinstance(anonimo, str):
        anonimo = anonimo.strip().lower() in ("1", "true", "sim", "s")
    id_encontrou = (
        None
        if anonimo
        else validar_id(dados.get("id_usuario_encontrou"), "ID de quem encontrou")
    )

    novo_status = obrigatorio(texto(dados, "status"), "Status", 30)
    registro = RegistroEncontro(
        id_registro=id_validado,
        id_objeto=atual.id_objeto,
        id_usuario_encontrou=id_encontrou,
        id_posto=validar_id(dados.get("id_posto"), "ID do posto de coleta"),
        id_funcionario_recebeu=validar_id(
            dados.get("id_funcionario_recebeu"), "ID do funcionário que recebeu"
        ),
        local_exato_encontrado=opcional(
            texto(dados, "local_exato_encontrado"), "Local exato", 150
        ),
        status=novo_status,
    )

    # A edição dos demais campos e a troca de status ficam na mesma transação.
    with conexao.transacao() as conn:
        atual_travado = repositorio.buscar_para_atualizar(id_validado, conn=conn)
        if atual_travado is None:
            raise ValueError(NAO_ENCONTRADO)

        status_mudou = novo_status != atual_travado.status
        if status_mudou:
            # Grava os demais campos mantendo o status antigo. Assim o trigger
            # não cria histórico sem funcionário antes do procedure.
            registro.status = atual_travado.status

        repositorio.atualizar(registro, conn=conn)

        if status_mudou:
            repositorio.atualizar_status(
                conn,
                id_validado,
                novo_status,
                registro.id_funcionario_recebeu,
            )

        registro.status = novo_status
        return registro


def excluir(id_registro):
    """Exclui encontro, objeto e anexos numa transação, se não houver dependências."""
    return exclusao_registro_service.excluir_encontro(id_registro)


def listar_historico(id_registro):
    id_validado = validar_id(id_registro, "ID do registro de encontro")
    return historico_status_repository.listar(id_registro=id_validado)
