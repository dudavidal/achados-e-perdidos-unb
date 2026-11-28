"""Persistência de Funcionario: SQL parametrizado, sem regras de tela."""

from database import conexao
from models.funcionario import Funcionario

COLUNAS = (
    "id_funcionario, id_usuario, id_posto, matricula_servidor, cargo"
)


def listar(
    id_usuario: int | None = None,
    id_posto: int | None = None,
    cargo: str = "",
) -> list[Funcionario]:
    """Lista funcionários por usuário, posto e/ou cargo."""
    sql = f"SELECT {COLUNAS} FROM Funcionario WHERE 1 = 1"
    parametros: list[object] = []

    if id_usuario is not None:
        sql += " AND id_usuario = %s"
        parametros.append(id_usuario)
    if id_posto is not None:
        sql += " AND id_posto = %s"
        parametros.append(id_posto)
    if cargo:
        sql += " AND cargo LIKE %s"
        parametros.append(f"%{cargo}%")

    sql += " ORDER BY id_funcionario"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, tuple(parametros))
            return [Funcionario.from_row(linha) for linha in cursor.fetchall()]
        finally:
            cursor.close()


def buscar_por_id(id_funcionario: int) -> Funcionario | None:
    """Busca um funcionário pela chave primária."""
    sql = f"SELECT {COLUNAS} FROM Funcionario WHERE id_funcionario = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_funcionario,))
            linha = cursor.fetchone()
            return Funcionario.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(funcionario: Funcionario) -> int:
    """Insere um funcionário; id_usuario é UNIQUE e as FKs são obrigatórias."""
    sql = (
        "INSERT INTO Funcionario "
        "(id_usuario, id_posto, matricula_servidor, cargo) "
        "VALUES (%s, %s, %s, %s)"
    )
    valores = (
        funcionario.id_usuario,
        funcionario.id_posto,
        funcionario.matricula_servidor,
        funcionario.cargo,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()


def atualizar(funcionario: Funcionario) -> bool:
    """Atualiza um funcionário. Retorna False se o ID não existir."""
    sql = (
        "UPDATE Funcionario SET id_usuario = %s, id_posto = %s, "
        "matricula_servidor = %s, cargo = %s WHERE id_funcionario = %s"
    )
    valores = (
        funcionario.id_usuario,
        funcionario.id_posto,
        funcionario.matricula_servidor,
        funcionario.cargo,
        funcionario.id_funcionario,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return cursor.rowcount > 0
        finally:
            cursor.close()


def excluir(id_funcionario: int) -> bool:
    """Exclui um funcionário. FKs com RESTRICT podem impedir."""
    sql = "DELETE FROM Funcionario WHERE id_funcionario = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (id_funcionario,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
