"""Regras de entrada de Categoria: valida os dados antes de chamar o repositório."""

from models.categoria import Categoria
from repositories import categoria_repository as repositorio
from services.comum import obrigatorio, opcional, texto, validar_id

# Tamanhos iguais aos do 01_schema.sql. descricao é TEXT (até 65.535 bytes).
TAMANHO_NOME = 50
TAMANHO_DESCRICAO = 65535


def montar_categoria(dados, id_categoria=None):
    """Valida o formulário e monta o objeto Categoria."""
    nome = obrigatorio(texto(dados, "nome_categoria"), "Nome da categoria", TAMANHO_NOME)
    descricao = opcional(texto(dados, "descricao"), "Descrição", TAMANHO_DESCRICAO)
    return Categoria(id_categoria=id_categoria, nome_categoria=nome, descricao=descricao)


def listar(filtros=None):
    return repositorio.listar(nome=texto(filtros or {}, "nome_categoria"))


def buscar(id_categoria):
    return repositorio.buscar_por_id(validar_id(id_categoria, "ID da categoria"))


def criar(dados):
    return repositorio.inserir(montar_categoria(dados))


def atualizar(id_categoria, dados):
    id_validado = validar_id(id_categoria, "ID da categoria")
    return repositorio.atualizar(montar_categoria(dados, id_validado))


def excluir(id_categoria):
    return repositorio.excluir(validar_id(id_categoria, "ID da categoria"))
