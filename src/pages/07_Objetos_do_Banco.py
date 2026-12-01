"""Demonstração dos objetos de banco criados para a entrega.

A página lê diretamente do MySQL as views (02_views.sql), o procedure
(03_procedures.sql) e os triggers (04_triggers.sql). Usa a mesma função de
conexão do restante do projeto (`database.conexao`).
"""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import pandas as pd
import streamlit as st

import ui
import ui_crud
from database import conexao
from services.comum import mensagem_erro_banco

TITULO = "Objetos do banco"
DESCRICAO = (
    "Veja as views, o código do procedure e o histórico preenchido pelo trigger "
    "direto no MySQL."
)

VIEWS = {
    "vw_objetos_encontrados": (
        "Objetos com status 'Encontrado', categoria, posto e data de entrega."
    ),
    "vw_reivindicacoes_pendentes": (
        "Reivindicações com análise 'Pendente', reclamante e objeto solicitado."
    ),
    "vw_resumo_objetos_por_categoria": (
        "Quantidade de objetos cadastrados em cada categoria."
    ),
}

STATUS_ENCONTRO = ["Encontrado", "Em devolução", "Devolvido"]

SQL_REGISTRO = """
SELECT
    r.id_registro,
    r.id_objeto,
    o.titulo,
    r.status AS status_registro,
    o.status AS status_objeto,
    r.id_funcionario_recebeu
FROM RegistroEncontro AS r
JOIN Objeto AS o ON o.id_objeto = r.id_objeto
WHERE r.id_registro = %s
"""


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


def consultar_um(sql, parametros=()):
    linhas = consultar(sql, parametros)
    return linhas[0] if linhas else None


def criar_da_view(nome):
    linhas = consultar(f"SHOW CREATE VIEW `{nome}`")
    return linhas[0] if linhas else None


def resultado_da_view(nome):
    return consultar(f"SELECT * FROM `{nome}`")


def criar_do_procedure():
    linhas = consultar("SHOW CREATE PROCEDURE `sp_alterar_status_registro`")
    return linhas[0] if linhas else None


def listar_triggers():
    return consultar("SHOW TRIGGERS")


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


def opcoes_registros():
    linhas = consultar(
        """
        SELECT r.id_registro, r.status, o.titulo
        FROM RegistroEncontro AS r
        JOIN Objeto AS o ON o.id_objeto = r.id_objeto
        ORDER BY r.id_registro
        """
    )
    return [
        (
            linha["id_registro"],
            f"{linha['id_registro']} · {linha['titulo']} · {linha['status']}",
        )
        for linha in linhas
    ]


def opcoes_funcionarios():
    linhas = consultar(
        """
        SELECT f.id_funcionario, u.nome, f.matricula_servidor
        FROM Funcionario AS f
        JOIN Usuario AS u ON u.id_usuario = f.id_usuario
        ORDER BY u.nome
        """
    )
    return [
        (
            linha["id_funcionario"],
            f"{linha['nome']} · matrícula {linha['matricula_servidor']}",
        )
        for linha in linhas
    ]


def executar_procedure(id_registro, status_novo, id_funcionario):
    """Chama sp_alterar_status_registro e devolve antes, depois e histórico.

    O procedure seta @sipa_id_funcionario na mesma sessão; por isso o trigger
    consegue gravar o funcionário responsável em HistoricoStatus.
    """
    with conexao.transacao() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(SQL_REGISTRO, (id_registro,))
            antes = cursor.fetchone()

            cursor.callproc(
                "sp_alterar_status_registro",
                (id_registro, status_novo, id_funcionario),
            )

            cursor.execute(SQL_REGISTRO, (id_registro,))
            depois = cursor.fetchone()

            cursor.execute(
                """
                SELECT id_historico, id_funcionario, status_anterior,
                       status_novo, data_alteracao
                FROM HistoricoStatus
                WHERE id_registro = %s
                ORDER BY id_historico DESC
                LIMIT 1
                """,
                (id_registro,),
            )
            historico = cursor.fetchone()
            return antes, depois, historico
        finally:
            cursor.close()


def mostrar_registro(titulo, dados):
    st.markdown(f"**{titulo}**")
    if not dados:
        st.info("Registro não encontrado.")
        return
    st.table(
        {
            "Registro": str(dados.get("id_registro") or "—"),
            "Objeto": f"{dados.get('id_objeto')} · {dados.get('titulo')}",
            "Status do registro": str(dados.get("status_registro") or "—"),
            "Status do objeto": str(dados.get("status_objeto") or "—"),
            "Funcionário que recebeu": str(
                dados.get("id_funcionario_recebeu") or "—"
            ),
        },
        border="horizontal",
        width="content",
    )


ui.cabecalho(TITULO, DESCRICAO)

aba_views, aba_procedure, aba_triggers = st.tabs(
    ["Views", "Procedure", "Trigger e histórico"]
)

with aba_views:
    with ui.cartao("db_views"):
        st.subheader("Views", anchor=False)
        nome_view = st.selectbox(
            "View",
            list(VIEWS),
            format_func=lambda nome: f"{nome} — {VIEWS[nome]}",
            key="db_view_escolhida",
        )

        definicao = executar("ler a view", criar_da_view, nome_view)
        if definicao:
            st.caption("Código da view (SHOW CREATE VIEW)")
            st.code(definicao.get("Create View", ""), language="sql")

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
            st.info("A view não retornou linhas.")

with aba_procedure:
    with ui.cartao("db_procedure"):
        st.subheader("sp_alterar_status_registro", anchor=False)
        st.caption(
            "Parâmetros reais: p_id_registro (INTEGER), p_status_novo "
            "(VARCHAR(30)) e p_id_funcionario (INTEGER). O procedure atualiza o "
            "status, o trigger sincroniza o objeto e grava o histórico."
        )

        codigo = executar("ler o procedure", criar_do_procedure)
        if codigo:
            st.caption("Código do procedure (SHOW CREATE PROCEDURE)")
            st.code(codigo.get("Create Procedure", ""), language="sql")

        with st.form("db_form_procedure"):
            id_registro = ui_crud.seletor(
                "Registro de encontro (p_id_registro)",
                opcoes_registros,
                "db_proc_registro",
            )
            status_novo = st.selectbox(
                "Novo status (p_status_novo)",
                STATUS_ENCONTRO,
                key="db_proc_status",
            )
            id_funcionario = ui_crud.seletor(
                "Funcionário responsável (p_id_funcionario)",
                opcoes_funcionarios,
                "db_proc_funcionario",
            )
            executar_proc = st.form_submit_button(
                "Executar procedure",
                type="primary",
                icon=":material/play_arrow:",
            )

        if executar_proc:
            if id_registro is None or id_funcionario is None:
                st.warning("Selecione o registro e o funcionário.")
            else:
                resultado = executar(
                    "executar o procedure",
                    executar_procedure,
                    id_registro,
                    status_novo,
                    id_funcionario,
                )
                if resultado is not None:
                    st.session_state["db_proc_resultado"] = resultado
                    st.session_state["db_proc_parametros"] = {
                        "id_registro": id_registro,
                        "status_novo": status_novo,
                        "id_funcionario": id_funcionario,
                    }
                    st.success("Procedure executado e transação confirmada.")

        resultado = st.session_state.get("db_proc_resultado")
        parametros = st.session_state.get("db_proc_parametros")
        if resultado:
            antes, depois, historico = resultado
            st.caption(
                "Última execução: registro "
                f"{parametros['id_registro']}, status {parametros['status_novo']}, "
                f"funcionário {parametros['id_funcionario']}."
            )
            col_antes, col_depois = st.columns(2)
            with col_antes:
                mostrar_registro("Antes", antes)
            with col_depois:
                mostrar_registro("Depois", depois)

            st.markdown("**Histórico gravado pelo trigger**")
            if historico:
                st.table(
                    {
                        "ID": str(historico.get("id_historico") or "—"),
                        "De": str(historico.get("status_anterior") or "—"),
                        "Para": str(historico.get("status_novo") or "—"),
                        "Funcionário": str(historico.get("id_funcionario") or "—"),
                        "Data": str(historico.get("data_alteracao") or "—"),
                    },
                    border="horizontal",
                    width="content",
                )
            else:
                st.info(
                    "Nenhuma linha nova: o trigger não grava histórico quando o "
                    "status não muda."
                )
        else:
            st.caption(
                "Selecione um registro e execute para comparar o antes e o depois."
            )

with aba_triggers:
    with ui.cartao("db_triggers"):
        st.subheader("Triggers", anchor=False)
        st.caption("SHOW TRIGGERS do banco achados_e_perdidos.")
        triggers = executar("listar os triggers", listar_triggers) or []
        if triggers:
            colunas = [
                "Trigger",
                "Event",
                "Table",
                "Timing",
                "Statement",
            ]
            st.dataframe(
                pd.DataFrame(triggers)[colunas],
                hide_index=True,
                width="stretch",
                alt="Triggers cadastrados no banco",
            )
        else:
            st.warning(
                "Nenhum trigger encontrado. Rode sql/00_recriar_banco.sql ou "
                "sql/04_triggers.sql."
            )

        st.subheader("Histórico de status", anchor=False)
        st.caption(
            "Tabela HistoricoStatus, preenchida por tr_historico_status_registro "
            "quando o status de RegistroEncontro muda."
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
