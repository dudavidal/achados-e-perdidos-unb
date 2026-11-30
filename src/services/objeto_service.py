"""Regras de entrada de Objeto e das fotos do objeto (Anexo)."""

from models.anexo import Anexo
from models.objeto import Objeto
from repositories import (
    anexo_repository,
    encontro_repository,
    objeto_repository as repositorio,
    perda_repository,
)
from services.comum import exigir, obrigatorio, opcional, salvar_alteracao, texto, validar_id

NAO_ENCONTRADO = "Nenhum objeto encontrado com esse ID."


def montar_objeto(dados, id_objeto=None):
    """Valida os dados do objeto. Também usado pelos registros de encontro e perda."""
    return Objeto(
        id_objeto=id_objeto,
        # Só confere se é número; se a categoria não existir, quem barra é a FK.
        id_categoria=validar_id(dados.get("id_categoria"), "ID da categoria"),
        titulo=obrigatorio(texto(dados, "titulo"), "Título", 100),
        descricao=opcional(texto(dados, "descricao"), "Descrição", 65535),
        marca=opcional(texto(dados, "marca"), "Marca", 50),
        cor=opcional(texto(dados, "cor"), "Cor", 30),
        status=obrigatorio(texto(dados, "status"), "Status", 30),
    )


def preparar_objeto(objeto, conn=None):
    """Evita duplicatas: reaproveita um objeto igual que ainda não tem registro.

    Se o objeto já estiver vinculado a um encontro ou perda, ele não pode ser
    reaproveitado (a FK é UNIQUE) e o chamador deve editar o registro existente.
    Devolve ``(objeto, reaproveitado)``.
    """
    existente = repositorio.buscar_duplicado(objeto, conn=conn)
    if existente is None:
        return objeto, False
    if (
        encontro_repository.listar(id_objeto=existente.id_objeto)
        or perda_repository.listar(id_objeto=existente.id_objeto)
    ):
        raise ValueError(
            "Já existe um objeto com esses dados vinculado a um registro. "
            "Edite o registro existente em vez de cadastrá-lo novamente."
        )
    objeto.id_objeto = existente.id_objeto
    return objeto, True


def montar_anexo(arquivo, id_objeto=None, id_devolucao=None):
    """Monta o Anexo a partir do arquivo enviado pelo st.file_uploader.

    Também usado por devolucao_service para o comprovante da devolução.
    """
    if arquivo is None:
        raise ValueError("Selecione um arquivo antes de enviar.")
    return Anexo(
        id_objeto=id_objeto,
        id_devolucao=id_devolucao,
        nome_arquivo=obrigatorio(arquivo.name, "Nome do arquivo", 100),
        tipo_arquivo=obrigatorio(arquivo.type or "", "Tipo do arquivo", 50),
        arquivo=arquivo.getvalue(),  # os bytes que vão para o LONGBLOB
    )


def listar(filtros):
    id_categoria = texto(filtros, "id_categoria")
    return repositorio.listar(
        id_categoria=validar_id(id_categoria, "ID da categoria") if id_categoria else None,
        titulo=texto(filtros, "titulo"),
        descricao=texto(filtros, "descricao"),
        status=texto(filtros, "status"),
    )


def buscar(id_objeto):
    id_validado = validar_id(id_objeto, "ID do objeto")
    return exigir(repositorio.buscar_por_id(id_validado), NAO_ENCONTRADO)


def criar(dados):
    return repositorio.inserir(montar_objeto(dados))


def atualizar(id_objeto, dados):
    id_validado = validar_id(id_objeto, "ID do objeto")
    objeto = montar_objeto(dados, id_validado)
    return salvar_alteracao(repositorio, objeto, id_validado, NAO_ENCONTRADO)


def excluir(id_objeto):
    id_validado = validar_id(id_objeto, "ID do objeto")
    return exigir(repositorio.excluir(id_validado), NAO_ENCONTRADO)


def enviar_foto(id_objeto, arquivo):
    anexo = montar_anexo(arquivo, id_objeto=validar_id(id_objeto, "ID do objeto"))
    return anexo_repository.inserir(anexo)


def listar_fotos(id_objeto):
    return anexo_repository.listar(id_objeto=validar_id(id_objeto, "ID do objeto"))
