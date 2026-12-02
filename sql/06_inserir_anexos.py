"""Insere em Anexo as fotos dos objetos e os comprovantes de devolução.

As fotos ficam em sql/anexos/ e os comprovantes em sql/anexos/comprovantes/.
Este script lê cada arquivo em modo binário e grava os bytes na coluna
LONGBLOB. Arquivos ausentes são apenas informados.
Execute depois de sql/05_dados.sql.
"""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = BASE_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from database import conexao

PASTA_ANEXOS = Path(__file__).resolve().parent / "anexos"
PASTA_COMPROVANTES = PASTA_ANEXOS / "comprovantes"

# Fotos de objeto: nome do arquivo -> (id_objeto, tipo_arquivo).
# Mapeamento explícito para não depender de interpretação do nome e nem de
# ordem de listagem de diretório.
IMAGENS = {
    "mochila_preta.jpg": (1, "image/jpeg"),
    "celular_preto.jpg": (2, "image/jpeg"),
    "fone_bluetooth.jpg": (3, "image/jpeg"),
    "garrafa_azul.jpg": (4, "image/jpeg"),
    "guarda_chuva_preto.jpg": (5, "image/jpeg"),
    "oculos_grau.jpg": (6, "image/jpeg"),
    "estojo_escolar.jpg": (7, "image/jpeg"),
    "calculadora_cientifica.jpg": (8, "image/jpeg"),
    "chaves_residenciais.jpg": (9, "image/jpeg"),
    "casaco_cinza.jpg": (10, "image/jpeg"),
    "carteira_marrom.jpg": (11, "image/jpeg"),
    "carregador_usb_c.jpg": (12, "image/jpeg"),
    "notebook_prata.jpg": (13, "image/jpeg"),
    "relogio_pulso.jpg": (14, "image/jpeg"),
    "livro_programacao.jpg": (15, "image/jpeg"),
}

# Comprovantes de devolução: nome do arquivo -> (id_devolucao, tipo_arquivo).
# Os arquivos ficam em sql/anexos/comprovantes/.
# As devoluções 1, 2 e 3 já existem em sql/05_dados.sql.
COMPROVANTES = {
    "comprovante_devolucao_1.jpg": (1, "image/jpeg"),
    "comprovante_devolucao_2.jpg": (2, "image/jpeg"),
    "comprovante_devolucao_3.jpg": (3, "image/jpeg"),
}

SQL_OBJETO = "SELECT id_objeto FROM Objeto WHERE id_objeto = %s"
SQL_DEVOLUCAO = "SELECT id_devolucao FROM Devolucao WHERE id_devolucao = %s"
SQL_EXISTENTE = (
    "SELECT id_anexo FROM Anexo WHERE nome_arquivo = %s "
    "AND id_objeto <=> %s AND id_devolucao <=> %s"
)
SQL_INSERIR = (
    "INSERT INTO Anexo "
    "(id_objeto, id_devolucao, nome_arquivo, tipo_arquivo, arquivo) "
    "VALUES (%s, %s, %s, %s, %s)"
)
SQL_ATUALIZAR = (
    "UPDATE Anexo SET tipo_arquivo = %s, arquivo = %s WHERE id_anexo = %s"
)


def _gravar(cursor, pasta, nome_arquivo, id_objeto, id_devolucao, tipo_arquivo):
    """Grava ou atualiza um anexo. Devolve (situacao, tamanho)."""
    caminho = pasta / nome_arquivo
    if not caminho.is_file():
        return "ausente", None

    if id_objeto is not None:
        cursor.execute(SQL_OBJETO, (id_objeto,))
        if cursor.fetchone() is None:
            return "sem_destino", None

    if id_devolucao is not None:
        cursor.execute(SQL_DEVOLUCAO, (id_devolucao,))
        if cursor.fetchone() is None:
            return "sem_destino", None

    with caminho.open("rb") as arquivo:
        conteudo = arquivo.read()

    cursor.execute(SQL_EXISTENTE, (nome_arquivo, id_objeto, id_devolucao))
    registro = cursor.fetchone()

    if registro is None:
        cursor.execute(
            SQL_INSERIR,
            (
                id_objeto,
                id_devolucao,
                nome_arquivo,
                tipo_arquivo,
                conteudo,
            ),
        )
        return "inserido", len(conteudo)

    cursor.execute(SQL_ATUALIZAR, (tipo_arquivo, conteudo, registro[0]))
    return "atualizado", len(conteudo)


def main() -> None:
    if not PASTA_ANEXOS.is_dir():
        print(f"Pasta nao encontrada: {PASTA_ANEXOS}")
        return

    if not PASTA_COMPROVANTES.is_dir():
        print(f"Pasta de comprovantes nao encontrada: {PASTA_COMPROVANTES}")

    resultados = {
        "inserido": [],
        "atualizado": [],
        "ausente": [],
        "sem_destino": [],
    }

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            for nome_arquivo, (id_objeto, tipo_arquivo) in IMAGENS.items():
                situacao, tamanho = _gravar(
                    cursor, PASTA_ANEXOS, nome_arquivo, id_objeto, None,
                    tipo_arquivo
                )
                resultados[situacao].append(
                    (nome_arquivo, f"Objeto {id_objeto}", tamanho)
                )

            for nome_arquivo, (id_devolucao, tipo_arquivo) in COMPROVANTES.items():
                situacao, tamanho = _gravar(
                    cursor, PASTA_COMPROVANTES, nome_arquivo, None,
                    id_devolucao, tipo_arquivo
                )
                resultados[situacao].append(
                    (nome_arquivo, f"Devolucao {id_devolucao}", tamanho)
                )
        finally:
            cursor.close()

    for nome, destino, tamanho in resultados["inserido"]:
        print(f"Inserido: {nome} -> {destino} ({tamanho} bytes)")
    for nome, destino, tamanho in resultados["atualizado"]:
        print(f"Atualizado: {nome} -> {destino} ({tamanho} bytes)")
    for nome, destino, _ in resultados["sem_destino"]:
        print(f"Destino nao encontrado no banco, ignorado: {nome} ({destino})")
    for nome, _, _ in resultados["ausente"]:
        print(f"Ainda nao disponivel, ignorado: {nome}")

    print(
        f"Resumo: {len(resultados['inserido'])} inseridos, "
        f"{len(resultados['atualizado'])} atualizados, "
        f"{len(resultados['ausente'])} ausentes, "
        f"{len(resultados['sem_destino'])} sem destino."
    )


if __name__ == "__main__":
    main()
