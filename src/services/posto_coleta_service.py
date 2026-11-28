"""Regras de entrada de PostoColeta: valida os dados antes de chamar o repositório."""

from models.posto_coleta import PostoColeta
from repositories import local_repository, posto_coleta_repository as repositorio
from services.comum import exigir, obrigatorio, opcional, salvar_alteracao, texto, validar_id

NAO_ENCONTRADO = "Nenhum posto de coleta encontrado com esse ID."


def montar_posto(dados, id_posto=None):
    """Valida o formulário e monta o objeto. Tamanhos iguais aos do 01_schema.sql."""
    return PostoColeta(
        id_posto=id_posto,
        # Só confere se é número; se o local não existir, quem barra é a FK.
        id_local=validar_id(dados.get("id_local"), "ID do local"),
        nome_posto=obrigatorio(texto(dados, "nome_posto"), "Nome do posto", 100),
        horario_funcionamento=opcional(
            texto(dados, "horario_funcionamento"), "Horário de funcionamento", 100
        ),
        telefone=opcional(texto(dados, "telefone"), "Telefone", 15),
    )


def listar(campus=""):
    """Lista os postos. O filtro por campus usa os locais daquele campus."""
    postos = repositorio.listar()
    campus = str(campus or "").strip()
    if campus:
        ids_locais = {local.id_local for local in local_repository.listar(campus=campus)}
        postos = [posto for posto in postos if posto.id_local in ids_locais]
    return postos


def buscar(id_posto):
    id_validado = validar_id(id_posto, "ID do posto")
    return exigir(repositorio.buscar_por_id(id_validado), NAO_ENCONTRADO)


def criar(dados):
    return repositorio.inserir(montar_posto(dados))


def atualizar(id_posto, dados):
    id_validado = validar_id(id_posto, "ID do posto")
    posto = montar_posto(dados, id_validado)
    return salvar_alteracao(repositorio, posto, id_validado, NAO_ENCONTRADO)


def excluir(id_posto):
    id_validado = validar_id(id_posto, "ID do posto")
    return exigir(repositorio.excluir(id_validado), NAO_ENCONTRADO)
