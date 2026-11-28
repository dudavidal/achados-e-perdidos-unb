"""Regras do registro de objeto encontrado (cria Objeto + RegistroEncontro)."""

from models.registro_encontro import RegistroEncontro
from repositories import encontro_repository as repositorio
from repositories import historico_status_repository, objeto_repository
from services.comum import (
    a_partir_de,
    exigir,
    obrigatorio,
    opcional,
    salvar_alteracao,
    texto,
    validar_id,
)
from services.objeto_service import montar_objeto

NAO_ENCONTRADO = "Nenhum registro de encontro encontrado com esse ID."


def registrar(dados):
    """Valida tudo e cria o Objeto e depois o RegistroEncontro que aponta para ele.

    Operação sobre duas tabelas relacionadas: o id gerado para o Objeto vira a
    FK do registro. Na entrega anônima, quem encontrou fica NULL.
    Devolve (id_objeto, id_registro).
    """
    objeto = montar_objeto({**dados, "status": "Encontrado"})
    id_encontrou = None
    if not dados.get("anonimo"):
        id_encontrou = validar_id(dados.get("id_usuario_encontrou"), "ID de quem encontrou")
    registro = RegistroEncontro(
        id_usuario_encontrou=id_encontrou,
        id_posto=validar_id(dados.get("id_posto"), "ID do posto de coleta"),
        id_funcionario_recebeu=validar_id(
            dados.get("id_funcionario_recebeu"), "ID do funcionário que recebeu"
        ),
        local_exato_encontrado=opcional(
            texto(dados, "local_exato_encontrado"), "Local exato", 150
        ),
    )

    registro.id_objeto = objeto_repository.inserir(objeto)
    try:
        return registro.id_objeto, repositorio.inserir(registro)
    except Exception:
        # Cada repositório usa a própria conexão, então não é uma transação só.
        # Se o registro falhar (ex.: posto inexistente), apaga o objeto recém-criado
        # para ele não ficar sobrando sem registro.
        objeto_repository.excluir(registro.id_objeto)
        raise


def listar(filtros):
    """Encontros filtrados pelo título/status do OBJETO e pela data de entrega.

    Devolve pares (registro, objeto) para a tela mostrar o título do objeto.
    """
    objetos = {
        objeto.id_objeto: objeto
        for objeto in objeto_repository.listar(
            titulo=texto(filtros, "titulo"), status=texto(filtros, "status")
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
        status=obrigatorio(texto(dados, "status"), "Status", 30),
    )
    return salvar_alteracao(repositorio, registro, id_validado, NAO_ENCONTRADO)


def excluir(id_registro):
    """Exclui o encontro; FKs com RESTRICT podem impedir (erro 1451)."""
    id_validado = validar_id(id_registro, "ID do registro de encontro")
    return exigir(repositorio.excluir(id_validado), NAO_ENCONTRADO)


def listar_historico(id_registro):
    id_validado = validar_id(id_registro, "ID do registro de encontro")
    return historico_status_repository.listar(id_registro=id_validado)
