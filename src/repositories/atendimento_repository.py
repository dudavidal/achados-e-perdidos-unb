"""Persistência de Atendimento: SQL parametrizado, sem regras de tela."""

from database import conexao
from models.atendimento import Atendimento

COLUNAS = (
    "id_atendimento, id_reivindicacao, id_funcionario, data_atendimento, "
    "resultado, observacao"
)


def listar(
    id_reivindicacao: int | None = None,
    id_funcionario: int | None = None,
) -> list[Atendimento]:
    """Lista atendimentos por reivindicação e/ou funcionário."""
    sql = f"SELECT {COLUNAS} FROM Atendimento WHERE 1 = 1"
    parametros: list[object] = []

    if id_reivindicacao is not None:
        sql += " AND id_reivindicacao = %s"
        parametros.append(id_reivindicacao)
    if id_funcionario is not None:
        sql += " AND id_funcionario = %s"
        parametros.append(id_funcionario)

    sql += " ORDER BY id_atendimento"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, tuple(parametros))
            return [Atendimento.from_row(linha) for linha in cursor.fetchall()]
        finally:
            cursor.close()


def buscar_por_id(id_atendimento: int) -> Atendimento | None:
    """Busca um atendimento pela chave primária."""
    sql = f"SELECT {COLUNAS} FROM Atendimento WHERE id_atendimento = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_atendimento,))
            linha = cursor.fetchone()
            return Atendimento.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(atendimento: Atendimento) -> int:
    """Insere um atendimento; data_atendimento vem do DEFAULT."""
    sql = (
        "INSERT INTO Atendimento "
        "(id_reivindicacao, id_funcionario, resultado, observacao) "
        "VALUES (%s, %s, %s, %s)"
    )
    valores = (
        atendimento.id_reivindicacao,
        atendimento.id_funcionario,
        atendimento.resultado,
        atendimento.observacao,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()


def atualizar(atendimento: Atendimento) -> bool:
    """Atualiza um atendimento; não altera data_atendimento."""
    sql = (
        "UPDATE Atendimento SET id_reivindicacao = %s, id_funcionario = %s, "
        "resultado = %s, observacao = %s WHERE id_atendimento = %s"
    )
    valores = (
        atendimento.id_reivindicacao,
        atendimento.id_funcionario,
        atendimento.resultado,
        atendimento.observacao,
        atendimento.id_atendimento,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return cursor.rowcount > 0
        finally:
            cursor.close()


def excluir(id_atendimento: int) -> bool:
    """Exclui um atendimento. FKs com RESTRICT podem impedir."""
    sql = "DELETE FROM Atendimento WHERE id_atendimento = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (id_atendimento,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
