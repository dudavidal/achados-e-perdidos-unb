"""Persistência de RegistroEncontro: SQL parametrizado, sem regras de tela."""

from typing import Any

from database import conexao
from models.registro_encontro import RegistroEncontro

COLUNAS = (
    "id_registro, id_objeto, id_usuario_encontrou, id_posto, "
    "id_funcionario_recebeu, data_hora_entrega, local_exato_encontrado, status"
)


def listar(
    id_objeto: int | None = None,
    id_usuario_encontrou: int | None = None,
    id_posto: int | None = None,
    id_funcionario_recebeu: int | None = None,
    status: str = "",
    conn: Any | None = None,
) -> list[RegistroEncontro]:
    """Lista registros de encontro pelos filtros informados."""
    sql = f"SELECT {COLUNAS} FROM RegistroEncontro WHERE 1 = 1"
    parametros: list[object] = []

    if id_objeto is not None:
        sql += " AND id_objeto = %s"
        parametros.append(id_objeto)
    if id_usuario_encontrou is not None:
        sql += " AND id_usuario_encontrou = %s"
        parametros.append(id_usuario_encontrou)
    if id_posto is not None:
        sql += " AND id_posto = %s"
        parametros.append(id_posto)
    if id_funcionario_recebeu is not None:
        sql += " AND id_funcionario_recebeu = %s"
        parametros.append(id_funcionario_recebeu)
    if status:
        sql += " AND status = %s"
        parametros.append(status)

    sql += " ORDER BY id_registro"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, tuple(parametros))
            return [
                RegistroEncontro.from_row(linha) for linha in cursor.fetchall()
            ]
        finally:
            cursor.close()


def buscar_por_id(
    id_registro: int, conn: Any | None = None
) -> RegistroEncontro | None:
    """Busca um registro de encontro pela chave primária."""
    sql = f"SELECT {COLUNAS} FROM RegistroEncontro WHERE id_registro = %s"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_registro,))
            linha = cursor.fetchone()
            return RegistroEncontro.from_row(linha) if linha else None
        finally:
            cursor.close()


def buscar_para_atualizar(
    id_registro: int, conn: Any
) -> RegistroEncontro | None:
    """Bloqueia o encontro com FOR UPDATE dentro da transação informada."""
    sql = f"SELECT {COLUNAS} FROM RegistroEncontro WHERE id_registro = %s FOR UPDATE"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_registro,))
            linha = cursor.fetchone()
            return RegistroEncontro.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(registro: RegistroEncontro, conn: Any | None = None) -> int:
    """Insere um encontro; data_hora_entrega usa o DEFAULT do banco."""
    sql = (
        "INSERT INTO RegistroEncontro "
        "(id_objeto, id_usuario_encontrou, id_posto, "
        "id_funcionario_recebeu, local_exato_encontrado, status) "
        "VALUES (%s, %s, %s, %s, %s, %s)"
    )
    valores = (
        registro.id_objeto,
        registro.id_usuario_encontrou,
        registro.id_posto,
        registro.id_funcionario_recebeu,
        registro.local_exato_encontrado,
        registro.status,
    )

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, valores)
            return int(cursor.lastrowid or 0)
        finally:
            cursor.close()


def atualizar(registro: RegistroEncontro, conn: Any | None = None) -> bool:
    """Atualiza um encontro; não altera data_hora_entrega."""
    sql = (
        "UPDATE RegistroEncontro SET id_objeto = %s, "
        "id_usuario_encontrou = %s, id_posto = %s, "
        "id_funcionario_recebeu = %s, local_exato_encontrado = %s, "
        "status = %s WHERE id_registro = %s"
    )
    valores = (
        registro.id_objeto,
        registro.id_usuario_encontrou,
        registro.id_posto,
        registro.id_funcionario_recebeu,
        registro.local_exato_encontrado,
        registro.status,
        registro.id_registro,
    )

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, valores)
            return cursor.rowcount > 0
        finally:
            cursor.close()


def atualizar_status(
    conn: Any,
    id_registro: int,
    novo_status: str,
    id_funcionario: int | None,
) -> None:
    """Troca o status pelo procedure, na mesma conexão/transação.

    O procedure ``sp_alterar_status_registro`` atualiza RegistroEncontro e seta
    ``@sipa_id_funcionario``; o trigger ``tr_historico_status_registro`` usa
    essa variável para gravar o funcionário responsável em HistoricoStatus.
    O commit continua sendo responsabilidade de quem abriu a transação.
    """
    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.callproc(
                "sp_alterar_status_registro",
                (id_registro, novo_status, id_funcionario),
            )
        finally:
            cursor.close()


def excluir(id_registro: int, conn: Any | None = None) -> bool:
    """Exclui um encontro. FKs com RESTRICT podem impedir."""
    sql = "DELETE FROM RegistroEncontro WHERE id_registro = %s"

    with conexao.conectar(conn) as conexao_ativa:
        cursor = conexao_ativa.cursor()
        try:
            cursor.execute(sql, (id_registro,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
