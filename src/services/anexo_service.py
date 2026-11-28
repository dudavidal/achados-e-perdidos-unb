"""Regras de consulta e visualização dos anexos salvos no banco."""

from repositories import anexo_repository as repositorio
from services.comum import validar_id


def listar(id_objeto=None, id_devolucao=None, nome_arquivo=""):
    """Lista anexos pelos filtros informados."""
    return repositorio.listar(
        id_objeto=validar_id(id_objeto, "ID do objeto") if id_objeto else None,
        id_devolucao=(
            validar_id(id_devolucao, "ID da devolução") if id_devolucao else None
        ),
        nome_arquivo=(nome_arquivo or "").strip(),
    )


def buscar(id_anexo):
    """Busca um anexo pela chave primária."""
    id_validado = validar_id(id_anexo, "ID do anexo")
    anexo = repositorio.buscar_por_id(id_validado)
    if anexo is None:
        raise ValueError("Nenhum anexo encontrado com esse ID.")
    return anexo
