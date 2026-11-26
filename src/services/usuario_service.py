from models.usuario import TIPOS_USUARIO, Usuario
from repositories import usuario_repository as repositorio


def texto(dados, campo):
    return str(dados.get(campo) or "").strip()


def validar_id(valor):
    valor = str(valor or "").strip()
    if not valor.isdigit() or int(valor) <= 0:
        raise ValueError("Informe um ID numérico válido.")
    return int(valor)


def montar_usuario(dados, id_usuario=None):
    nome = texto(dados, "nome")
    email = texto(dados, "email")
    cpf = texto(dados, "cpf")
    telefone = texto(dados, "telefone")
    tipo = texto(dados, "tipo_usuario")

    if not nome or len(nome) > 100:
        raise ValueError("Informe um nome com até 100 caracteres.")
    if len(email) > 100 or "@" not in email or "." not in email.split("@")[-1]:
        raise ValueError("Informe um e-mail válido com até 100 caracteres.")
    if cpf and (not cpf.isdigit() or len(cpf) != 11):
        raise ValueError("O CPF deve ter exatamente 11 números.")
    if len(telefone) > 15:
        raise ValueError("O telefone deve ter no máximo 15 caracteres.")
    if tipo not in TIPOS_USUARIO:
        raise ValueError("Informe um tipo de usuário válido.")

    return Usuario(
        id_usuario=id_usuario,
        cpf=cpf or None,
        nome=nome,
        email=email,
        telefone=telefone or None,
        tipo_usuario=tipo,
    )


def listar(filtros):
    return repositorio.listar(
        nome=texto(filtros, "nome"),
        email=texto(filtros, "email"),
        tipo_usuario=texto(filtros, "tipo_usuario"),
    )


def buscar(id_usuario):
    return repositorio.buscar_por_id(validar_id(id_usuario))


def criar(dados):
    return repositorio.inserir(montar_usuario(dados))


def atualizar(id_usuario, dados):
    return repositorio.atualizar(montar_usuario(dados, validar_id(id_usuario)))


def excluir(id_usuario):
    return repositorio.excluir(validar_id(id_usuario))
