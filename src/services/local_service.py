"""Regras de entrada de Local: valida os dados antes de chamar o repositório."""

from models.local import Local
from repositories import local_repository as repositorio
from services.comum import obrigatorio, opcional, texto, validar_id

# Tamanhos iguais aos do 01_schema.sql.
TAMANHO_CAMPUS = 50
TAMANHO_BLOCO = 100
TAMANHO_REFERENCIA = 150


def montar_local(dados, id_local=None):
    """Valida o formulário e monta o objeto Local."""
    campus = obrigatorio(texto(dados, "campus"), "Campus", TAMANHO_CAMPUS)
    bloco = obrigatorio(texto(dados, "bloco_predio"), "Bloco ou prédio", TAMANHO_BLOCO)
    referencia = opcional(
        texto(dados, "ponto_referencia"), "Ponto de referência", TAMANHO_REFERENCIA
    )
    return Local(
        id_local=id_local,
        campus=campus,
        bloco_predio=bloco,
        ponto_referencia=referencia,
    )


def listar(filtros=None):
    filtros = filtros or {}
    return repositorio.listar(
        campus=texto(filtros, "campus"),
        bloco_predio=texto(filtros, "bloco_predio"),
    )


def buscar(id_local):
    return repositorio.buscar_por_id(validar_id(id_local, "ID do local"))


def criar(dados):
    return repositorio.inserir(montar_local(dados))


def atualizar(id_local, dados):
    id_validado = validar_id(id_local, "ID do local")
    return repositorio.atualizar(montar_local(dados, id_validado))


def excluir(id_local):
    return repositorio.excluir(validar_id(id_local, "ID do local"))
