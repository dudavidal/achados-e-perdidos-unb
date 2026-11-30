"""Persistência de Reivindicacao: SQL parametrizado, sem regras de tela."""

from typing import Any

from database import conexao
from models.reivindicacao import Reivindicacao

COLUNAS = (
    "id_reivindicacao, id_registro, id_usuario_reclamante, id_perda, "
    "data_solicitacao, descricao_comprovacao, status_analise"
)


def listar(
    id_registro: int | None = None,
    id_usuario_reclamante: int | None = None,
    id_perda: int | None = None,
    status_analise: str = "",
    conn: Any | None = None,
) -> list[Reivindicacao]:
    """Lista reivindicações pelos filtros informados."""
    sql = f"SELECT {COLUNAS} FROM Reivindicacao WHERE 1 = 1"
    parametros: list[object] = []

    if id_registro is not None:
        sql += " AND id_registro = %s"
        parametros.append(id_registro)
    if id_usuario_reclamante is not None:
        sql += " AND id_usuario_reclamante = %s"
        parametros.append(id_usuario_reclamante)
    if id_perda is not None:
        sql += " AND id_perda = %s"
        parametros.append(id_perda)
    if status_analise:
        sql += " AND status_analise = %s"
        parametros.append(status_analise)

    sql += " ORDER BY id_reivindicacao"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, tuple(parametros))
            return [
                Reivindicacao.from_row(linha) for linha in cursor.fetchall()
            ]
        finally:
            cursor.close()


def contar_dependencias(
    id_registro: int | None = None,
    id_perda: int | None = None,
    conn: Any | None = None,
) -> dict[str, int]:
    """Conta Atendimento e Devolucao ligados ao encontro/perda informado."""
    condicao = "r.id_registro = %s" if id_registro is not None else "r.id_perda = %s"
    valor = id_registro if id_registro is not None else id_perda
    sql = (
        "SELECT "
        "(SELECT COUNT(*) FROM Atendimento a "
        " JOIN Reivindicacao r ON r.id_reivindicacao = a.id_reivindicacao "
        f" WHERE {condicao}) AS atendimentos, "
        "(SELECT COUNT(*) FROM Devolucao d "
        " JOIN Reivindicacao r ON r.id_reivindicacao = d.id_reivindicacao "
        f" WHERE {condicao}) AS devolucoes"
    )

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, (valor, valor))
            linha = cursor.fetchone() or {}
            return {
                "atendimentos": int(linha.get("atendimentos") or 0),
                "devolucoes": int(linha.get("devolucoes") or 0),
            }
        finally:
            cursor.close()


def buscar_por_id(
    id_reivindicacao: int, conn: Any | None = None
) -> Reivindicacao | None:
    """Busca uma reivindicação pela chave primária."""
    sql = f"SELECT {COLUNAS} FROM Reivindicacao WHERE id_reivindicacao = %s"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_reivindicacao,))
            linha = cursor.fetchone()
            return Reivindicacao.from_row(linha) if linha else None
        finally:
            cursor.close()


def buscar_para_atualizar(
    id_reivindicacao: int, conn: Any
) -> Reivindicacao | None:
    """Bloqueia a reivindicação com FOR UPDATE dentro da transação informada."""
    sql = f"SELECT {COLUNAS} FROM Reivindicacao WHERE id_reivindicacao = %s FOR UPDATE"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_reivindicacao,))
            linha = cursor.fetchone()
            return Reivindicacao.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(reivindicacao: Reivindicacao) -> int:
    """Insere uma reivindicação; data_solicitacao vem do DEFAULT."""
    sql = (
        "INSERT INTO Reivindicacao "
        "(id_registro, id_usuario_reclamante, id_perda, "
        "descricao_comprovacao, status_analise) "
        "VALUES (%s, %s, %s, %s, %s)"
    )
    valores = (
        reivindicacao.id_registro,
        reivindicacao.id_usuario_reclamante,
        reivindicacao.id_perda,
        reivindicacao.descricao_comprovacao,
        reivindicacao.status_analise,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()


def atualizar(
    reivindicacao: Reivindicacao, conn: Any | None = None
) -> bool:
    """Atualiza uma reivindicação; não altera data_solicitacao."""
    sql = (
        "UPDATE Reivindicacao SET id_registro = %s, "
        "id_usuario_reclamante = %s, id_perda = %s, "
        "descricao_comprovacao = %s, status_analise = %s "
        "WHERE id_reivindicacao = %s"
    )
    valores = (
        reivindicacao.id_registro,
        reivindicacao.id_usuario_reclamante,
        reivindicacao.id_perda,
        reivindicacao.descricao_comprovacao,
        reivindicacao.status_analise,
        reivindicacao.id_reivindicacao,
    )

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, valores)
            return cursor.rowcount > 0
        finally:
            cursor.close()


def excluir(id_reivindicacao: int) -> bool:
    """Exclui uma reivindicação. FKs com RESTRICT podem impedir."""
    sql = "DELETE FROM Reivindicacao WHERE id_reivindicacao = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (id_reivindicacao,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
