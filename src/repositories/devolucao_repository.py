"""Persistência de Devolucao: SQL parametrizado, sem regras de tela."""

from typing import Any

from database import conexao
from models.devolucao import Devolucao

COLUNAS = (
    "id_devolucao, id_reivindicacao, id_funcionario_responsavel, descricao, "
    "data_devolucao"
)


def listar(
    id_reivindicacao: int | None = None,
    id_funcionario_responsavel: int | None = None,
    conn: Any | None = None,
) -> list[Devolucao]:
    """Lista devoluções por reivindicação e/ou funcionário responsável."""
    sql = f"SELECT {COLUNAS} FROM Devolucao WHERE 1 = 1"
    parametros: list[object] = []

    if id_reivindicacao is not None:
        sql += " AND id_reivindicacao = %s"
        parametros.append(id_reivindicacao)
    if id_funcionario_responsavel is not None:
        sql += " AND id_funcionario_responsavel = %s"
        parametros.append(id_funcionario_responsavel)

    sql += " ORDER BY id_devolucao"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, tuple(parametros))
            return [Devolucao.from_row(linha) for linha in cursor.fetchall()]
        finally:
            cursor.close()


def buscar_por_id(id_devolucao: int, conn: Any | None = None) -> Devolucao | None:
    """Busca uma devolução pela chave primária."""
    sql = f"SELECT {COLUNAS} FROM Devolucao WHERE id_devolucao = %s"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_devolucao,))
            linha = cursor.fetchone()
            return Devolucao.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(devolucao: Devolucao, conn: Any | None = None) -> int:
    """Insere uma devolução; id_reivindicacao é UNIQUE."""
    sql = (
        "INSERT INTO Devolucao "
        "(id_reivindicacao, id_funcionario_responsavel, descricao) "
        "VALUES (%s, %s, %s)"
    )
    valores = (
        devolucao.id_reivindicacao,
        devolucao.id_funcionario_responsavel,
        devolucao.descricao,
    )

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()


def atualizar(devolucao: Devolucao, conn: Any | None = None) -> bool:
    """Atualiza uma devolução; não altera data_devolucao."""
    sql = (
        "UPDATE Devolucao SET id_reivindicacao = %s, "
        "id_funcionario_responsavel = %s, descricao = %s "
        "WHERE id_devolucao = %s"
    )
    valores = (
        devolucao.id_reivindicacao,
        devolucao.id_funcionario_responsavel,
        devolucao.descricao,
        devolucao.id_devolucao,
    )

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, valores)
            return cursor.rowcount > 0
        finally:
            cursor.close()


def excluir(id_devolucao: int) -> bool:
    """Exclui uma devolução. FKs com RESTRICT podem impedir."""
    sql = "DELETE FROM Devolucao WHERE id_devolucao = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (id_devolucao,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
