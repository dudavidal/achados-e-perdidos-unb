"""Regras do registro de objeto perdido (cria Objeto + RegistroPerda)."""

from models.registro_perda import RegistroPerda
from repositories import objeto_repository, perda_repository as repositorio
from services.comum import a_partir_de, opcional, texto, validar_id
from services.objeto_service import montar_objeto


def registrar(dados):
    """Valida tudo e cria o Objeto e depois o RegistroPerda (mesmo esquema do encontro).

    Devolve (id_objeto, id_perda).
    """
    objeto = montar_objeto({**dados, "status": "Registrado"})
    if not dados.get("data_perda"):
        raise ValueError("Informe a data da perda.")
    perda = RegistroPerda(
        id_usuario=validar_id(dados.get("id_usuario"), "ID do usuário que perdeu"),
        id_local=validar_id(dados.get("id_local"), "ID do local"),
        data_perda=dados.get("data_perda"),
        descricao=opcional(texto(dados, "observacao"), "Observações", 65535),
    )

    perda.id_objeto = objeto_repository.inserir(objeto)
    try:
        return perda.id_objeto, repositorio.inserir(perda)
    except Exception:
        # Se a perda falhar (ex.: local inexistente), apaga o objeto recém-criado.
        objeto_repository.excluir(perda.id_objeto)
        raise


def listar(filtros):
    """Perdas filtradas pelo título/status do OBJETO e pela data da perda.

    Devolve pares (perda, objeto).
    """
    objetos = {
        objeto.id_objeto: objeto
        for objeto in objeto_repository.listar(
            titulo=texto(filtros, "titulo"), status=texto(filtros, "status")
        )
    }
    return [
        (perda, objetos[perda.id_objeto])
        for perda in repositorio.listar()
        if perda.id_objeto in objetos
        and a_partir_de(perda.data_perda, filtros.get("data_inicial"))
    ]
