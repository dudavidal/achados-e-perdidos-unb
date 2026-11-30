"""Persistência de Atendimento: SQL parametrizado, sem regras de tela."""

from typing import Any

from database import conexao
from models.atendimento import Atendimento


def inserir(atendimento: Atendimento, conn: Any | None = None) -> int:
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

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()
