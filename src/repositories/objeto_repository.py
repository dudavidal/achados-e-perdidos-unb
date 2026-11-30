"""Persistência de Objeto: SQL parametrizado, sem regras de tela."""

from typing import Any

from database import conexao
from models.objeto import Objeto

COLUNAS = (
    "id_objeto, id_categoria, titulo, descricao, marca, cor, status, "
    "data_cadastro"
)


def listar(
    id_categoria: int | None = None,
    titulo: str = "",
    descricao: str = "",
    status: str = "",
) -> list[Objeto]:
    """Lista objetos por categoria, título, descrição e/ou status.

    Título e descrição são combinados com OR quando os dois são informados:
    o termo digitado pelo usuário pode estar em qualquer um deles.
    """
    sql = f"SELECT {COLUNAS} FROM Objeto WHERE 1 = 1"
    parametros: list[object] = []

    if id_categoria is not None:
        sql += " AND id_categoria = %s"
        parametros.append(id_categoria)
    if titulo or descricao:
        condicoes: list[str] = []
        if titulo:
            condicoes.append("titulo LIKE %s")
            parametros.append(f"%{titulo}%")
        if descricao:
            condicoes.append("descricao LIKE %s")
            parametros.append(f"%{descricao}%")
        sql += " AND (" + " OR ".join(condicoes) + ")"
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


def buscar_por_id(id_objeto: int, conn: Any | None = None) -> Objeto | None:
    """Busca um objeto pela chave primária."""
    sql = f"SELECT {COLUNAS} FROM Objeto WHERE id_objeto = %s"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_objeto,))
            linha = cursor.fetchone()
            return Objeto.from_row(linha) if linha else None
        finally:
            cursor.close()


def buscar_para_atualizar(id_objeto: int, conn: Any) -> Objeto | None:
    """Bloqueia o objeto com FOR UPDATE dentro da transação informada."""
    sql = f"SELECT {COLUNAS} FROM Objeto WHERE id_objeto = %s FOR UPDATE"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_objeto,))
            linha = cursor.fetchone()
            return Objeto.from_row(linha) if linha else None
        finally:
            cursor.close()


def buscar_duplicado(objeto: Objeto, conn: Any | None = None) -> Objeto | None:
    """Busca um objeto com os mesmos dados cadastrais (ignora status e PK).

    COALESCE trata campos opcionais vazios como NULL no banco, para que duas
    entradas equivalentes não passem a parecer diferentes.
    """
    sql = (
        f"SELECT {COLUNAS} FROM Objeto WHERE id_categoria = %s AND titulo = %s "
        "AND COALESCE(descricao, '') = %s AND COALESCE(marca, '') = %s "
        "AND COALESCE(cor, '') = %s ORDER BY id_objeto LIMIT 1"
    )
    valores = (
        objeto.id_categoria,
        objeto.titulo,
        objeto.descricao or "",
        objeto.marca or "",
        objeto.cor or "",
    )

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, valores)
            linha = cursor.fetchone()
            return Objeto.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(objeto: Objeto, conn: Any | None = None) -> int:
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

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()


def atualizar(objeto: Objeto, conn: Any | None = None) -> bool:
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

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, valores)
            return cursor.rowcount > 0
        finally:
            cursor.close()


def excluir(id_objeto: int, conn: Any | None = None) -> bool:
    """Exclui um objeto. FKs com RESTRICT podem impedir."""
    sql = "DELETE FROM Objeto WHERE id_objeto = %s"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, (id_objeto,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
