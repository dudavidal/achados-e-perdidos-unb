"""Persistência de Objeto: SQL parametrizado, sem regras de tela."""

from database import conexao
from models.objeto import Objeto

COLUNAS = (
    "id_objeto, id_categoria, titulo, descricao, marca, cor, status, "
    "data_cadastro"
)


def listar(
    id_categoria: int | None = None,
    titulo: str = "",
    status: str = "",
) -> list[Objeto]:
    """Lista objetos por categoria, título e/ou status."""
    sql = f"SELECT {COLUNAS} FROM Objeto WHERE 1 = 1"
    parametros: list[object] = []

    if id_categoria is not None:
        sql += " AND id_categoria = %s"
        parametros.append(id_categoria)
    if titulo:
        sql += " AND titulo LIKE %s"
        parametros.append(f"%{titulo}%")
    if status:
        sql += " AND status = %s"
        parametros.append(status)

    sql += " ORDER BY id_objeto"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, tuple(parametros))
            return [Objeto.from_row(linha) for linha in cursor.fetchall()]
        finally:
            cursor.close()


def buscar_por_id(id_objeto: int) -> Objeto | None:
    """Busca um objeto pela chave primária."""
    sql = f"SELECT {COLUNAS} FROM Objeto WHERE id_objeto = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_objeto,))
            linha = cursor.fetchone()
            return Objeto.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(objeto: Objeto) -> int:
    """Insere um objeto; data_cadastro fica com o DEFAULT do banco."""
    sql = (
        "INSERT INTO Objeto "
        "(id_categoria, titulo, descricao, marca, cor, status) "
        "VALUES (%s, %s, %s, %s, %s, %s)"
    )
    valores = (
        objeto.id_categoria,
        objeto.titulo,
        objeto.descricao,
        objeto.marca,
        objeto.cor,
        objeto.status,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()


def atualizar(objeto: Objeto) -> bool:
    """Atualiza os dados do objeto; não altera data_cadastro."""
    sql = (
        "UPDATE Objeto SET id_categoria = %s, titulo = %s, descricao = %s, "
        "marca = %s, cor = %s, status = %s WHERE id_objeto = %s"
    )
    valores = (
        objeto.id_categoria,
        objeto.titulo,
        objeto.descricao,
        objeto.marca,
        objeto.cor,
        objeto.status,
        objeto.id_objeto,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return cursor.rowcount > 0
        finally:
            cursor.close()


def excluir(id_objeto: int) -> bool:
    """Exclui um objeto. FKs com RESTRICT podem impedir."""
    sql = "DELETE FROM Objeto WHERE id_objeto = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (id_objeto,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
