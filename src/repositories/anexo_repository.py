"""Persistência de Anexo: SQL parametrizado, sem regras de tela.

O banco aplica ck_anexo_destino: pelo menos um entre id_objeto e
id_devolucao deve estar preenchido.
"""

from typing import Any

from database import conexao
from models.anexo import Anexo

COLUNAS = (
    "id_anexo, id_objeto, id_devolucao, nome_arquivo, tipo_arquivo, arquivo"
)


def listar(
    id_objeto: int | None = None,
    id_devolucao: int | None = None,
    nome_arquivo: str = "",
    conn: Any | None = None,
) -> list[Anexo]:
    """Lista anexos por objeto, devolução e/ou nome de arquivo."""
    sql = f"SELECT {COLUNAS} FROM Anexo WHERE 1 = 1"
    parametros: list[object] = []

    if id_objeto is not None:
        sql += " AND id_objeto = %s"
        parametros.append(id_objeto)
    if id_devolucao is not None:
        sql += " AND id_devolucao = %s"
        parametros.append(id_devolucao)
    if nome_arquivo:
        sql += " AND nome_arquivo LIKE %s"
        parametros.append(f"%{nome_arquivo}%")

    sql += " ORDER BY id_anexo"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, tuple(parametros))
            return [Anexo.from_row(linha) for linha in cursor.fetchall()]
        finally:
            cursor.close()


def buscar_por_id(id_anexo: int) -> Anexo | None:
    """Busca um anexo pela chave primária."""
    sql = f"SELECT {COLUNAS} FROM Anexo WHERE id_anexo = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_anexo,))
            linha = cursor.fetchone()
            return Anexo.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(anexo: Anexo, conn: Any | None = None) -> int:
    """Insere um anexo; arquivo é enviado como bytes."""
    sql = (
        "INSERT INTO Anexo "
        "(id_objeto, id_devolucao, nome_arquivo, tipo_arquivo, arquivo) "
        "VALUES (%s, %s, %s, %s, %s)"
    )
    valores = (
        anexo.id_objeto,
        anexo.id_devolucao,
        anexo.nome_arquivo,
        anexo.tipo_arquivo,
        anexo.arquivo,
    )

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()


def atualizar(anexo: Anexo) -> bool:
    """Atualiza um anexo, inclusive o conteúdo do arquivo."""
    sql = (
        "UPDATE Anexo SET id_objeto = %s, id_devolucao = %s, "
        "nome_arquivo = %s, tipo_arquivo = %s, arquivo = %s "
        "WHERE id_anexo = %s"
    )
    valores = (
        anexo.id_objeto,
        anexo.id_devolucao,
        anexo.nome_arquivo,
        anexo.tipo_arquivo,
        anexo.arquivo,
        anexo.id_anexo,
    )

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, valores)
            return cursor.rowcount > 0
        finally:
            cursor.close()


def excluir(id_anexo: int, conn: Any | None = None) -> bool:
    """Exclui um anexo."""
    sql = "DELETE FROM Anexo WHERE id_anexo = %s"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, (id_anexo,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
