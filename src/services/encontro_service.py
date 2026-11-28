"""Regras do registro de objeto encontrado (cria Objeto + RegistroEncontro)."""

from models.registro_encontro import RegistroEncontro
from repositories import encontro_repository as repositorio
from repositories import historico_status_repository, objeto_repository
from services.comum import a_partir_de, opcional, texto, validar_id
from services.objeto_service import montar_objeto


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


def listar_historico(id_registro):
    id_validado = validar_id(id_registro, "ID do registro de encontro")
    return historico_status_repository.listar(id_registro=id_validado)
