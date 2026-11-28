"""Persistência de PostoColeta: único lugar desta entidade que escreve SQL."""

from database import conexao
from models.posto_coleta import PostoColeta

# As consultas fazem JOIN com Local para mostrar onde o posto fica,
# em vez de só o número do id_local.
SELECT_POSTO = (
    "SELECT p.id_posto, p.id_local, p.nome_posto, p.horario_funcionamento, "
    "p.telefone, l.campus, l.bloco_predio "
    "FROM PostoColeta p "
    "JOIN Local l ON l.id_local = p.id_local"
)


def listar(campus: str = "", nome_posto: str = "") -> list[PostoColeta]:
    """Lista postos, com filtros opcionais pelo campus do local e pelo nome."""
    sql = SELECT_POSTO + " WHERE 1 = 1"
    parametros: list[object] = []

    if campus:
        sql += " AND l.campus LIKE %s"
        parametros.append(f"%{campus}%")
    if nome_posto:
        sql += " AND p.nome_posto LIKE %s"
        parametros.append(f"%{nome_posto}%")

    sql += " ORDER BY l.campus, p.nome_posto"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, tuple(parametros))
            return [PostoColeta.from_row(linha) for linha in cursor.fetchall()]
        finally:
            cursor.close()


def buscar_por_id(id_posto: int) -> PostoColeta | None:
    """Busca um posto pela chave primária."""
    sql = SELECT_POSTO + " WHERE p.id_posto = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, (id_posto,))
            linha = cursor.fetchone()
            return PostoColeta.from_row(linha) if linha else None
        finally:
            cursor.close()


def inserir(posto: PostoColeta) -> int:
    """Insere um posto e devolve o id gerado pelo AUTO_INCREMENT.

    Se o id_local não existir, o MySQL recusa por causa da FK (erro 1452).
    """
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
    """Atualiza um posto. Retorna False se o ID não existir."""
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
            # rowcount do MySQL conta só linhas que MUDARAM. Se o usuário salvar
            # sem alterar nada, vem 0 mesmo o ID existindo; por isso confere de novo.
            if cursor.rowcount > 0:
                return True
            cursor.execute(
                "SELECT 1 FROM PostoColeta WHERE id_posto = %s", (posto.id_posto,)
            )
            return cursor.fetchone() is not None
        finally:
            cursor.close()


def excluir(id_posto: int) -> bool:
    """Exclui um posto. Retorna False se o ID não existir.

    Se algum Funcionario ou RegistroEncontro usar o posto, o MySQL bloqueia
    (FK com ON DELETE RESTRICT) e levanta o erro 1451, traduzido pelo service.
    """
    sql = "DELETE FROM PostoColeta WHERE id_posto = %s"

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, (id_posto,))
            return cursor.rowcount > 0
        finally:
            cursor.close()
