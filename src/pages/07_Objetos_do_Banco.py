"""Views e histórico de status gravados pelo banco.

A página lê diretamente do MySQL as views (02_views.sql) e o histórico
preenchido pelo trigger (04_triggers.sql). Usa a mesma função de conexão do
restante do projeto (`database.conexao`).
"""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import pandas as pd
import streamlit as st

import ui
from database import conexao
from services.comum import mensagem_erro_banco

TITULO = "Objetos do banco"
DESCRICAO = (
    "Veja as views do banco e o histórico de status gravado automaticamente "
    "pelo trigger."
)

VIEWS = {
    "vw_objetos_encontrados": {
        "titulo": "Objetos encontrados",
        "descricao": "Mostra os objetos que foram achados, com categoria, posto e data de entrega.",
    },
    "vw_reivindicacoes_pendentes": {
        "titulo": "Reivindicações pendentes",
        "descricao": "Mostra os pedidos de reivindicação que ainda estão aguardando análise.",
    },
    "vw_resumo_objetos_por_categoria": {
        "titulo": "Resumo por categoria",
        "descricao": "Mostra quantos objetos foram cadastrados em cada categoria.",
    },
}


def executar(acao, funcao, *args):
    """Executa uma consulta e converte erros do banco em mensagem de tela."""
    try:
        return funcao(*args)
    except ValueError as erro:
        st.warning(str(erro))
    except Exception as erro:
        st.error(f"Não foi possível {acao}: {mensagem_erro_banco(erro)}")
    return None


def consultar(sql, parametros=()):
    """Executa um SELECT e devolve uma lista de dicionários."""
    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, parametros)
            return cursor.fetchall()
        finally:
            cursor.close()


def resultado_da_view(nome):
    return consultar(f"SELECT * FROM `{nome}`")


def listar_historico(limite=50):
    return consultar(
        """
        SELECT
            h.id_historico,
            h.id_registro,
            o.titulo AS objeto,
            COALESCE(u.nome, '(sem funcionário)') AS funcionario,
            h.status_anterior,
            h.status_novo,
            h.data_alteracao
        FROM HistoricoStatus AS h
        JOIN RegistroEncontro AS r ON r.id_registro = h.id_registro
        JOIN Objeto AS o ON o.id_objeto = r.id_objeto
        LEFT JOIN Funcionario AS f ON f.id_funcionario = h.id_funcionario
        LEFT JOIN Usuario AS u ON u.id_usuario = f.id_usuario
        ORDER BY h.id_historico DESC
        LIMIT %s
        """,
        (int(limite),),
    )


ui.cabecalho(TITULO, DESCRICAO)

aba_views, aba_triggers = st.tabs(["Views", "Trigger e histórico"])

with aba_views:
    with ui.cartao("db_views"):
        st.subheader("Views", anchor=False)
        st.caption(
            "Consultas prontas do banco. Selecione uma para ver os resultados atualizados."
        )
        nome_view = st.selectbox(
            "Consulta",
            list(VIEWS),
            format_func=lambda nome: VIEWS[nome]["titulo"],
            key="db_view_escolhida",
        )
        st.write(VIEWS[nome_view]["descricao"])

        linhas = executar("consultar a view", resultado_da_view, nome_view) or []
        st.caption(f"Resultado: {len(linhas)} linha(s).")
        if linhas:
            st.dataframe(
                pd.DataFrame(linhas),
                hide_index=True,
                width="stretch",
                alt=f"Resultado da view {nome_view}",
            )
        else:
            st.info("Essa consulta não retornou linhas no momento.")

with aba_triggers:
    with ui.cartao("db_triggers"):
        st.subheader("Histórico de status", anchor=False)
        st.caption(
            "Sempre que um status muda no sistema, o trigger grava uma linha "
            "aqui automaticamente. É a prova de que o banco aceitou a alteração."
        )
        historico = executar("listar o histórico", listar_historico) or []
        if historico:
            st.dataframe(
                pd.DataFrame(historico),
                hide_index=True,
                width="stretch",
                alt="Histórico de status gravado pelo trigger",
            )
            st.caption(f"{len(historico)} alteração(ões) exibida(s).")
        else:
            ui.tabela_vazia(
                [
                    "id_historico",
                    "id_registro",
                    "objeto",
                    "funcionario",
                    "status_anterior",
                    "status_novo",
                    "data_alteracao",
                ],
                "Nenhuma alteração de status registrada.",
            )
