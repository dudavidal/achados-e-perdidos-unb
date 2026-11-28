"""Persistência de Categoria: SQL parametrizado, sem regras de tela."""

from database import conexao
from models.categoria import Categoria

COLUNAS = "id_categoria, nome_categoria, descricao"


def listar(nome_categoria: str = "") -> list[Categoria]:
    """Lista categorias com filtro opcional por nome."""
    sql = f"SELECT {COLUNAS} FROM Categoria WHERE 1 = 1"
    parametros: list[object] = []

    if nome_categoria:
        sql += " AND nome_categoria LIKE %s"
        parametros.append(f"%{nome_categoria}%")

    sql += " ORDER BY id_categoria"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, tuple(parametros))
            return [Categoria.from_row(linha) for linha in cursor.fetchall()]
        finally:
            cursor.close()


def buscar_por_id(id_categoria: int) -> Categoria | None:
    """Busca uma categoria pela chave primária."""
    sql = f"SELECT {COLUNAS} FROM Categoria WHERE id_categoria = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_categoria,))
            linha = cursor.fetchone()
            return Categoria.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(categoria: Categoria) -> int:
    """Insere uma categoria; nome_categoria é UNIQUE."""
    sql = "INSERT INTO Categoria (nome_categoria, descricao) VALUES (%s, %s)"
    valores = (categoria.nome_categoria, categoria.descricao)

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()


def atualizar(categoria: Categoria) -> bool:
    """Atualiza uma categoria. Retorna False se o ID não existir."""
    sql = (
        "UPDATE Categoria SET nome_categoria = %s, descricao = %s "
        "WHERE id_categoria = %s"
    )
    valores = (
        categoria.nome_categoria,
        categoria.descricao,
        categoria.id_categoria,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return cursor.rowcount > 0
        finally:
            cursor.close()


def excluir(id_categoria: int) -> bool:
    """Exclui uma categoria. FKs com RESTRICT podem impedir."""
    sql = "DELETE FROM Categoria WHERE id_categoria = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (id_categoria,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
