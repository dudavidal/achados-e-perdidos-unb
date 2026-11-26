"""Persistência de Usuario: único lugar desta camada que escreve SQL."""

from database import conexao
from models.usuario import Usuario

COLUNAS = "id_usuario, cpf, nome, email, telefone, tipo_usuario"


def listar(nome: str = "", email: str = "", tipo_usuario: str = "") -> list[Usuario]:
    """Lista usuários com filtros opcionais."""
    sql = f"SELECT {COLUNAS} FROM Usuario WHERE 1 = 1"
    parametros: list[object] = []

    if nome:
        sql += " AND nome LIKE %s"
        parametros.append(f"%{nome}%")
    if email:
        sql += " AND email LIKE %s"
        parametros.append(f"%{email}%")
    if tipo_usuario:
        sql += " AND tipo_usuario = %s"
        parametros.append(tipo_usuario)

    sql += " ORDER BY id_usuario"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, tuple(parametros))
            return [Usuario.from_row(linha) for linha in cursor.fetchall()]
        finally:
            cursor.close()


def buscar_por_id(id_usuario: int) -> Usuario | None:
    """Busca um usuário pela chave primária."""
    sql = f"SELECT {COLUNAS} FROM Usuario WHERE id_usuario = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_usuario,))
            linha = cursor.fetchone()
            return Usuario.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(usuario: Usuario) -> int:
    """Insere um usuário e devolve o id gerado pelo banco."""
    sql = (
        "INSERT INTO Usuario (cpf, nome, email, telefone, tipo_usuario) "
        "VALUES (%s, %s, %s, %s, %s)"
    )
    valores = (
        usuario.cpf or None,
        usuario.nome,
        usuario.email,
        usuario.telefone or None,
        usuario.tipo_usuario,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()


def atualizar(usuario: Usuario) -> bool:
    """Atualiza um usuário existente. Retorna False se o ID não existir."""
    sql = (
        "UPDATE Usuario SET cpf = %s, nome = %s, email = %s, "
        "telefone = %s, tipo_usuario = %s WHERE id_usuario = %s"
    )
    valores = (
        usuario.cpf or None,
        usuario.nome,
        usuario.email,
        usuario.telefone or None,
        usuario.tipo_usuario,
        usuario.id_usuario,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return cursor.rowcount > 0
        finally:
            cursor.close()


def excluir(id_usuario: int) -> bool:
    """Exclui um usuário. Retorna False se o ID não existir."""
    sql = "DELETE FROM Usuario WHERE id_usuario = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (id_usuario,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
