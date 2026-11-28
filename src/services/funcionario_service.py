"""Regras de entrada de Funcionario: valida os dados antes de chamar o repositório."""

from models.funcionario import Funcionario
from repositories import funcionario_repository as repositorio
from services.comum import exigir, obrigatorio, salvar_alteracao, texto, validar_id

NAO_ENCONTRADO = "Nenhum funcionário encontrado com esse ID."


def montar_funcionario(dados, id_funcionario=None):
    """Valida o formulário e monta o objeto. Tamanhos iguais aos do 01_schema.sql."""
    return Funcionario(
        id_funcionario=id_funcionario,
        # Só confere se são números; se não existirem, quem barra é a FK.
        id_usuario=validar_id(dados.get("id_usuario"), "ID do usuário"),
        id_posto=validar_id(dados.get("id_posto"), "ID do posto de coleta"),
        matricula_servidor=obrigatorio(
            texto(dados, "matricula_servidor"), "Matrícula do servidor", 20
        ),
        cargo=obrigatorio(texto(dados, "cargo"), "Cargo", 50),
    )


def listar():
    return repositorio.listar()


def buscar(id_funcionario):
    id_validado = validar_id(id_funcionario, "ID do funcionário")
    return exigir(repositorio.buscar_por_id(id_validado), NAO_ENCONTRADO)


def criar(dados):
    return repositorio.inserir(montar_funcionario(dados))


def atualizar(id_funcionario, dados):
    id_validado = validar_id(id_funcionario, "ID do funcionário")
    funcionario = montar_funcionario(dados, id_validado)
    return salvar_alteracao(repositorio, funcionario, id_validado, NAO_ENCONTRADO)


def excluir(id_funcionario):
    id_validado = validar_id(id_funcionario, "ID do funcionário")
    return exigir(repositorio.excluir(id_validado), NAO_ENCONTRADO)
