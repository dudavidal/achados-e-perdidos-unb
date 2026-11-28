"""Regras de entrada de Local: valida os dados antes de chamar o repositório."""

from models.local import Local
from repositories import local_repository as repositorio
from services.comum import exigir, obrigatorio, opcional, salvar_alteracao, texto, validar_id

NAO_ENCONTRADO = "Nenhum local encontrado com esse ID."


def montar_local(dados, id_local=None):
    """Valida o formulário e monta o objeto. Tamanhos iguais aos do 01_schema.sql."""
    return Local(
        id_local=id_local,
        campus=obrigatorio(texto(dados, "campus"), "Campus", 50),
        bloco_predio=obrigatorio(texto(dados, "bloco_predio"), "Bloco ou prédio", 100),
        ponto_referencia=opcional(
            texto(dados, "ponto_referencia"), "Ponto de referência", 150
        ),
    )


def listar():
    return repositorio.listar()


def buscar(id_local):
    id_validado = validar_id(id_local, "ID do local")
    return exigir(repositorio.buscar_por_id(id_validado), NAO_ENCONTRADO)


def criar(dados):
    return repositorio.inserir(montar_local(dados))


def atualizar(id_local, dados):
    id_validado = validar_id(id_local, "ID do local")
    local = montar_local(dados, id_validado)
    return salvar_alteracao(repositorio, local, id_validado, NAO_ENCONTRADO)


def excluir(id_local):
    id_validado = validar_id(id_local, "ID do local")
    return exigir(repositorio.excluir(id_validado), NAO_ENCONTRADO)
