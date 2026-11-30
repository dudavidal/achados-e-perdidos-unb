"""Conexão MySQL usada pelo SIPA-UnB.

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


def _abrir() -> Any:
    """Cria a conexão MySQL com as configurações do ambiente."""
    import mysql.connector

    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "achados_e_perdidos"),
        charset="utf8mb4",
        collation="utf8mb4_unicode_ci",
    )


@contextmanager
def conectar(existente: Any | None = None) -> Iterator[Any]:
    """Abre, confirma/reverte e fecha uma conexão MySQL.

    Quando ``existente`` é informado, a conexão é apenas emprestada: quem a
    abriu continua responsável por confirmar ou reverter a transação. Isso
    permite que vários repositórios participem da mesma transação.
    """
    if existente is not None:
        yield existente
        return

    conexao = _abrir()
    try:
        yield conexao
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()


@contextmanager
def transacao() -> Iterator[Any]:
    """Transação única para operações que envolvem mais de uma tabela.

    Todas as escritas feitas com a conexão devolvida são confirmadas juntas;
    qualquer exceção reverte o trabalho inteiro, sem objetos órfãos.
    """
    conexao = _abrir()
    conexao.autocommit = False
    try:
        yield conexao
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()
