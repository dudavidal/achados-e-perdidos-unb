"""Regras de entrada de PostoColeta: valida os dados antes de chamar o repositório."""

from models.posto_coleta import PostoColeta
from repositories import posto_coleta_repository as repositorio
from services.comum import obrigatorio, opcional, texto, validar_id

# Tamanhos iguais aos do 01_schema.sql.
TAMANHO_NOME = 100
TAMANHO_HORARIO = 100
TAMANHO_TELEFONE = 15


def montar_posto(dados, id_posto=None):
    """Valida o formulário e monta o objeto PostoColeta."""
    nome = obrigatorio(texto(dados, "nome_posto"), "Nome do posto", TAMANHO_NOME)
    # Só confere se é um número; se o local não existir, quem barra é a FK no banco.
    id_local = validar_id(dados.get("id_local"), "ID do local")
    horario = opcional(
        texto(dados, "horario_funcionamento"), "Horário de funcionamento", TAMANHO_HORARIO
    )
    telefone = opcional(texto(dados, "telefone"), "Telefone", TAMANHO_TELEFONE)
    return PostoColeta(
        id_posto=id_posto,
        id_local=id_local,
        nome_posto=nome,
        horario_funcionamento=horario,
        telefone=telefone,
    )


def listar(filtros=None):
    filtros = filtros or {}
    return repositorio.listar(
        campus=texto(filtros, "campus"),
        nome_posto=texto(filtros, "nome_posto"),
    )


def buscar(id_posto):
    return repositorio.buscar_por_id(validar_id(id_posto, "ID do posto"))


def criar(dados):
    return repositorio.inserir(montar_posto(dados))


def atualizar(id_posto, dados):
    id_validado = validar_id(id_posto, "ID do posto")
    return repositorio.atualizar(montar_posto(dados, id_validado))


def excluir(id_posto):
    return repositorio.excluir(validar_id(id_posto, "ID do posto"))
