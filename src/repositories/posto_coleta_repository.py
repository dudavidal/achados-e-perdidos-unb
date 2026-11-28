"""Persistência de PostoColeta: SQL parametrizado, sem regras de tela."""

from database import conexao
from models.posto_coleta import PostoColeta

COLUNAS = (
    "id_posto, id_local, nome_posto, horario_funcionamento, telefone"
)


def listar(id_local: int | None = None, nome_posto: str = "") -> list[PostoColeta]:
    """Lista postos de coleta por local e/ou nome."""
    sql = f"SELECT {COLUNAS} FROM PostoColeta WHERE 1 = 1"
    parametros: list[object] = []

    if id_local is not None:
        sql += " AND id_local = %s"
        parametros.append(id_local)
    if nome_posto:
        sql += " AND nome_posto LIKE %s"
        parametros.append(f"%{nome_posto}%")

    sql += " ORDER BY id_posto"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, tuple(parametros))
            return [PostoColeta.from_row(linha) for linha in cursor.fetchall()]
        finally:
            cursor.close()


def buscar_por_id(id_posto: int) -> PostoColeta | None:
    """Busca um posto de coleta pela chave primária."""
    sql = f"SELECT {COLUNAS} FROM PostoColeta WHERE id_posto = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_posto,))
            linha = cursor.fetchone()
            return PostoColeta.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(posto: PostoColeta) -> int:
    """Insere um posto de coleta; id_local deve existir em Local."""
    sql = (
        "INSERT INTO PostoColeta "
        "(id_local, nome_posto, horario_funcionamento, telefone) "
        "VALUES (%s, %s, %s, %s)"
    )
    valores = (
        posto.id_local,
        posto.nome_posto,
        posto.horario_funcionamento,
        posto.telefone,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()


def atualizar(posto: PostoColeta) -> bool:
    """Atualiza um posto de coleta. Retorna False se o ID não existir."""
    sql = (
        "UPDATE PostoColeta SET id_local = %s, nome_posto = %s, "
        "horario_funcionamento = %s, telefone = %s WHERE id_posto = %s"
    )
    valores = (
        posto.id_local,
        posto.nome_posto,
        posto.horario_funcionamento,
        posto.telefone,
        posto.id_posto,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return cursor.rowcount > 0
        finally:
            cursor.close()


def excluir(id_posto: int) -> bool:
    """Exclui um posto de coleta. FKs com RESTRICT podem impedir."""
    sql = "DELETE FROM PostoColeta WHERE id_posto = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (id_posto,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
