"""Persistência de HistoricoStatus: SQL parametrizado, sem regras de tela."""

from typing import Any

from database import conexao
from models.historico_status import HistoricoStatus

COLUNAS = (
    "id_historico, id_registro, id_funcionario, status_anterior, "
    "status_novo, data_alteracao"
)


def listar(
    id_registro: int | None = None,
    id_funcionario: int | None = None,
    status_novo: str = "",
) -> list[HistoricoStatus]:
    """Lista o histórico por registro, funcionário e/ou status novo."""
    sql = f"SELECT {COLUNAS} FROM HistoricoStatus WHERE 1 = 1"
    parametros: list[object] = []

    if id_registro is not None:
        sql += " AND id_registro = %s"
        parametros.append(id_registro)
    if id_funcionario is not None:
        sql += " AND id_funcionario = %s"
        parametros.append(id_funcionario)
    if status_novo:
        sql += " AND status_novo = %s"
        parametros.append(status_novo)

    sql += " ORDER BY id_historico"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, tuple(parametros))
            return [
                HistoricoStatus.from_row(linha) for linha in cursor.fetchall()
            ]
        finally:
            cursor.close()


def contar(id_registro: int, conn: Any | None = None) -> int:
    """Conta alterações de status já registradas para o encontro informado."""
    sql = "SELECT COUNT(*) FROM HistoricoStatus WHERE id_registro = %s"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, (id_registro,))
            return int(cursor.fetchone()[0] or 0)
        finally:
            cursor.close()


def buscar_por_id(id_historico: int) -> HistoricoStatus | None:
    """Busca um registro de histórico pela chave primária."""
    sql = f"SELECT {COLUNAS} FROM HistoricoStatus WHERE id_historico = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_historico,))
            linha = cursor.fetchone()
            return HistoricoStatus.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(historico: HistoricoStatus) -> int:
    """Insere no histórico; data_alteracao vem do DEFAULT do banco."""
    sql = (
        "INSERT INTO HistoricoStatus "
        "(id_registro, id_funcionario, status_anterior, status_novo) "
        "VALUES (%s, %s, %s, %s)"
    )
    valores = (
        historico.id_registro,
        historico.id_funcionario,
        historico.status_anterior,
        historico.status_novo,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()


def atualizar(historico: HistoricoStatus) -> bool:
    """Atualiza o histórico; não altera data_alteracao."""
    sql = (
        "UPDATE HistoricoStatus SET id_registro = %s, id_funcionario = %s, "
        "status_anterior = %s, status_novo = %s WHERE id_historico = %s"
    )
    valores = (
        historico.id_registro,
        historico.id_funcionario,
        historico.status_anterior,
        historico.status_novo,
        historico.id_historico,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return cursor.rowcount > 0
        finally:
            cursor.close()


def excluir(id_historico: int) -> bool:
    """Exclui um registro de histórico. FKs podem impedir."""
    sql = "DELETE FROM HistoricoStatus WHERE id_historico = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (id_historico,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
