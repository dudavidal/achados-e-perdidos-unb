"""Insere em Anexo o conteúdo binário das fotos dos objetos.

As imagens ficam em sql/anexos/. Este script lê cada arquivo em modo binário
e grava os bytes na coluna LONGBLOB. Arquivos ausentes são apenas informados.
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

# Nome do arquivo -> (id_objeto, tipo_arquivo). Mapeamento explícito para não
# depender de interpretação do nome e nem de ordem de listagem de diretório.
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

SQL_OBJETO = "SELECT id_objeto FROM Objeto WHERE id_objeto = %s"
SQL_EXISTENTE = (
    "SELECT id_anexo FROM Anexo WHERE nome_arquivo = %s AND id_objeto = %s"
)
SQL_INSERIR = (
    "INSERT INTO Anexo "
    "(id_objeto, id_devolucao, nome_arquivo, tipo_arquivo, arquivo) "
    "VALUES (%s, NULL, %s, %s, %s)"
)
SQL_ATUALIZAR = (
    "UPDATE Anexo SET tipo_arquivo = %s, arquivo = %s WHERE id_anexo = %s"
)


def main() -> None:
    if not PASTA_ANEXOS.is_dir():
        print(f"Pasta nao encontrada: {PASTA_ANEXOS}")
        return

    inseridos = []
    atualizados = []
    ausentes = []
    sem_objeto = []

    with conexao.conectar() as conn:
        cursor = conn.cursor()
        try:
            for nome_arquivo, (id_objeto, tipo_arquivo) in IMAGENS.items():
                caminho = PASTA_ANEXOS / nome_arquivo

                if not caminho.is_file():
                    ausentes.append(nome_arquivo)
                    continue

                cursor.execute(SQL_OBJETO, (id_objeto,))
                if cursor.fetchone() is None:
                    sem_objeto.append(nome_arquivo)
                    continue

                with caminho.open("rb") as arquivo:
                    conteudo = arquivo.read()

                cursor.execute(SQL_EXISTENTE, (nome_arquivo, id_objeto))
                registro = cursor.fetchone()

                if registro is None:
                    cursor.execute(
                        SQL_INSERIR,
                        (id_objeto, nome_arquivo, tipo_arquivo, conteudo),
                    )
                    inseridos.append((nome_arquivo, id_objeto, len(conteudo)))
                else:
                    cursor.execute(
                        SQL_ATUALIZAR,
                        (tipo_arquivo, conteudo, registro[0]),
                    )
                    atualizados.append((nome_arquivo, id_objeto, len(conteudo)))
        finally:
            cursor.close()

    for nome, id_objeto, tamanho in inseridos:
        print(f"Inserido: {nome} -> Objeto {id_objeto} ({tamanho} bytes)")
    for nome, id_objeto, tamanho in atualizados:
        print(f"Atualizado: {nome} -> Objeto {id_objeto} ({tamanho} bytes)")
    for nome in sem_objeto:
        print(f"Objeto nao encontrado no banco, ignorado: {nome}")
    for nome in ausentes:
        print(f"Ainda nao disponivel, ignorado: {nome}")

    print(
        f"Resumo: {len(inseridos)} inseridos, {len(atualizados)} atualizados, "
        f"{len(ausentes)} ausentes, {len(sem_objeto)} sem objeto."
    )


if __name__ == "__main__":
    main()
