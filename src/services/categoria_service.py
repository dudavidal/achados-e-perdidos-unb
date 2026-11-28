"""Regras de entrada de Categoria: valida os dados antes de chamar o repositório."""

from models.categoria import Categoria
from repositories import categoria_repository as repositorio
from services.comum import exigir, obrigatorio, opcional, salvar_alteracao, texto, validar_id

NAO_ENCONTRADO = "Nenhuma categoria encontrada com esse ID."


def montar_categoria(dados, id_categoria=None):
    """Valida o formulário e monta o objeto. Tamanhos iguais aos do 01_schema.sql."""
    return Categoria(
        id_categoria=id_categoria,
        nome_categoria=obrigatorio(texto(dados, "nome_categoria"), "Nome da categoria", 50),
        descricao=opcional(texto(dados, "descricao"), "Descrição", 65535),
    )


def listar():
    return repositorio.listar()


def buscar(id_categoria):
    id_validado = validar_id(id_categoria, "ID da categoria")
    return exigir(repositorio.buscar_por_id(id_validado), NAO_ENCONTRADO)


def criar(dados):
    return repositorio.inserir(montar_categoria(dados))


def atualizar(id_categoria, dados):
    id_validado = validar_id(id_categoria, "ID da categoria")
    categoria = montar_categoria(dados, id_validado)
    return salvar_alteracao(repositorio, categoria, id_validado, NAO_ENCONTRADO)


def excluir(id_categoria):
    id_validado = validar_id(id_categoria, "ID da categoria")
    return exigir(repositorio.excluir(id_validado), NAO_ENCONTRADO)
