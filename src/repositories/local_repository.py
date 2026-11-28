"""Persistência de Local: SQL parametrizado, sem regras de tela."""

from database import conexao
from models.local import Local

COLUNAS = "id_local, campus, bloco_predio, ponto_referencia"


def listar(campus: str = "") -> list[Local]:
    """Lista locais com filtro opcional por campus."""
    sql = f"SELECT {COLUNAS} FROM Local WHERE 1 = 1"
    parametros: list[object] = []

    if campus:
        sql += " AND campus LIKE %s"
        parametros.append(f"%{campus}%")

    sql += " ORDER BY id_local"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, tuple(parametros))
            return [Local.from_row(linha) for linha in cursor.fetchall()]
        finally:
            cursor.close()


def buscar_por_id(id_local: int) -> Local | None:
    """Busca um local pela chave primária."""
    sql = f"SELECT {COLUNAS} FROM Local WHERE id_local = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_local,))
            linha = cursor.fetchone()
            return Local.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(local: Local) -> int:
    """Insere um local e devolve o id gerado pelo banco."""
    sql = (
        "INSERT INTO Local (campus, bloco_predio, ponto_referencia) "
        "VALUES (%s, %s, %s)"
    )
    valores = (local.campus, local.bloco_predio, local.ponto_referencia)

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()


def atualizar(local: Local) -> bool:
    """Atualiza um local. Retorna False se o ID não existir."""
    sql = (
        "UPDATE Local SET campus = %s, bloco_predio = %s, "
        "ponto_referencia = %s WHERE id_local = %s"
    )
    valores = (
        local.campus,
        local.bloco_predio,
        local.ponto_referencia,
        local.id_local,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return cursor.rowcount > 0
        finally:
            cursor.close()


def excluir(id_local: int) -> bool:
    """Exclui um local. FKs com RESTRICT podem impedir a exclusão."""
    sql = "DELETE FROM Local WHERE id_local = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (id_local,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
