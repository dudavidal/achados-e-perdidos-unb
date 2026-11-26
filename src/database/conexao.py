"""Conexão MySQL usada pelo exemplo de CRUD de Usuario.

Variáveis de ambiente: DB_HOST, DB_PORT, DB_USER, DB_PASSWORD e DB_NAME.
O driver é importado dentro da função para a interface continuar abrindo mesmo
quando o banco não estiver configurado.
"""

import os
from contextlib import contextmanager
from typing import Any, Iterator


@contextmanager
def conectar() -> Iterator[Any]:
    """Abre, confirma/reverte e fecha uma conexão MySQL."""
    import mysql.connector

    conexao = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "achados_e_perdidos"),
    )
    try:
        yield conexao
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()
