"""Persistência de Atendimento: SQL parametrizado, sem regras de tela."""

from database import conexao
from models.atendimento import Atendimento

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
