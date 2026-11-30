"""Persistência de RegistroPerda: SQL parametrizado, sem regras de tela."""

from typing import Any

from database import conexao
from models.registro_perda import RegistroPerda

COLUNAS = (
    "id_perda, id_objeto, id_usuario, id_local, data_perda, descricao, "
    "data_registro, status"
)


def listar(
    id_objeto: int | None = None,
    id_usuario: int | None = None,
    id_local: int | None = None,
    status: str = "",
    conn: Any | None = None,
) -> list[RegistroPerda]:
    """Lista registros de perda pelos filtros informados."""
    sql = f"SELECT {COLUNAS} FROM RegistroPerda WHERE 1 = 1"
    parametros: list[object] = []

    if id_objeto is not None:
        sql += " AND id_objeto = %s"
        parametros.append(id_objeto)
    if id_usuario is not None:
        sql += " AND id_usuario = %s"
        parametros.append(id_usuario)
    if id_local is not None:
        sql += " AND id_local = %s"
        parametros.append(id_local)
    if status:
        sql += " AND status = %s"
        parametros.append(status)

    sql += " ORDER BY id_perda"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, tuple(parametros))
            return [RegistroPerda.from_row(linha) for linha in cursor.fetchall()]
        finally:
            cursor.close()


def buscar_por_id(id_perda: int, conn: Any | None = None) -> RegistroPerda | None:
    """Busca um registro de perda pela chave primária."""
    sql = f"SELECT {COLUNAS} FROM RegistroPerda WHERE id_perda = %s"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_perda,))
            linha = cursor.fetchone()
            return RegistroPerda.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(registro: RegistroPerda, conn: Any | None = None) -> int:
    """Insere uma perda; data_registro usa o DEFAULT do banco."""
    sql = (
        "INSERT INTO RegistroPerda "
        "(id_objeto, id_usuario, id_local, data_perda, descricao, status) "
        "VALUES (%s, %s, %s, %s, %s, %s)"
    )
    valores = (
        registro.id_objeto,
        registro.id_usuario,
        registro.id_local,
        registro.data_perda,
        registro.descricao,
        registro.status,
    )

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()


def atualizar(registro: RegistroPerda, conn: Any | None = None) -> bool:
    """Atualiza uma perda; não altera data_registro."""
    sql = (
        "UPDATE RegistroPerda SET id_objeto = %s, id_usuario = %s, "
        "id_local = %s, data_perda = %s, descricao = %s, status = %s "
        "WHERE id_perda = %s"
    )
    valores = (
        registro.id_objeto,
        registro.id_usuario,
        registro.id_local,
        registro.data_perda,
        registro.descricao,
        registro.status,
        registro.id_perda,
    )

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, valores)
            return cursor.rowcount > 0
        finally:
            cursor.close()


def excluir(id_perda: int, conn: Any | None = None) -> bool:
    """Exclui uma perda. FKs com RESTRICT podem impedir."""
    sql = "DELETE FROM RegistroPerda WHERE id_perda = %s"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, (id_perda,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
