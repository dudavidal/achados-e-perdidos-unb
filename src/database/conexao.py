"""Conexão MySQL usada pelo exemplo de CRUD de Usuario.

Variáveis de ambiente: DB_HOST, DB_PORT, DB_USER, DB_PASSWORD e DB_NAME.
O driver é importado dentro da função para a interface continuar abrindo mesmo
quando o banco não estiver configurado.
"""

import os
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from dotenv import load_dotenv

# Carrega as credenciais do .env da raiz do projeto antes de ler DB_*.
RAIZ_PROJETO = Path(__file__).resolve().parents[2]
load_dotenv(RAIZ_PROJETO / ".env")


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
        charset="utf8mb4",
        collation="utf8mb4_unicode_ci",
    )
    try:
        yield conexao
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()
