"""Consultas com filtros sobre objetos, registros, reivindicações e histórico."""

from pathlib import Path
import sys

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import sessao
import ui
from repositories import memoria

TITULO = "Consultas"
DESCRICAO = "Filtre e consulte os dados registrados no sistema."

ui.configurar(TITULO, DESCRICAO, ":material/bar_chart:")
ui.navegacao()
ui.cabecalho(TITULO, DESCRICAO)

categorias = {
    c["nome_categoria"]: c["id_categoria"] for c in memoria.listar_categorias()
}
postos = {
    f"{p['nome_posto']} — {p['campus']}": p["id_posto"]
    for p in memoria.listar_postos()
}

with ui.card("filtros_consultas"):
    st.subheader("Filtros", anchor=False)
    col_termo, col_categoria, col_status = st.columns(3)
    with col_termo:
        termo = st.text_input("Termo no título", key="consulta_termo")
    with col_categoria:
        categoria = st.selectbox(
            "Categoria", ["Todas"] + list(categorias), key="consulta_categoria"
        )
    with col_status:
        status = st.selectbox(
            "Status",
            ["Todos", "Registrado", "Encontrado", "Ativo", "Em devolução", "Devolvido"],
            key="consulta_status",
        )

filtros = {
    "termo": termo,
    "id_categoria": categorias.get(categoria),
    "status": None if status == "Todos" else status,
}

col_resumo1, col_resumo2, col_resumo3 = st.columns(3)
with col_resumo1:
    st.metric("Objetos", len(memoria.listar_objetos()))
with col_resumo2:
    st.metric("Encontros", len(memoria.listar_registros_encontro()))
with col_resumo3:
    st.metric("Perdas", len(memoria.listar_registros_perda()))

aba_objetos, aba_encontros, aba_perdas, aba_reiv, aba_hist = st.tabs(
    ["Objetos", "Encontros", "Perdas", "Reivindicações", "Histórico de status"]
)

with aba_objetos:
    objetos = memoria.listar_objetos(filtros)
    with ui.card("consulta_objetos"):
        st.subheader(f"Objetos ({len(objetos)})", anchor=False)
        if objetos:
            st.dataframe(
                [
                    {
                        "ID": o["id_objeto"],
                        "Título": o["titulo"],
                        "Categoria": o["categoria"],
                        "Marca": o["marca"] or "—",
                        "Cor": o["cor"] or "—",
                        "Status": o["status"],
                        "Fotos": memoria.contar_anexos_objeto(o["id_objeto"]),
                    }
                    for o in objetos
                ],
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("Nenhum objeto corresponde aos filtros.")

with aba_encontros:
    with ui.card("consulta_encontros"):
        st.subheader("Encontros", anchor=False)
        posto_filtro = st.selectbox(
            "Posto de coleta", ["Todos"] + list(postos), key="consulta_posto"
        )
        registros = [
            r
            for r in memoria.listar_registros_encontro()
            if posto_filtro == "Todos" or r["id_posto"] == postos[posto_filtro]
        ]
        if registros:
            st.dataframe(
                [
                    {
                        "ID": r["id_registro"],
                        "Objeto": r["objeto"],
                        "Posto": r["posto"],
                        "Encontrou": r["encontrou"],
                        "Recebeu": r["recebeu"],
                        "Entrega": r["data_hora_entrega"],
                        "Status": r["status"],
                    }
                    for r in registros
                ],
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("Nenhum encontro corresponde ao filtro.")

with aba_perdas:
    with ui.card("consulta_perdas"):
        st.subheader("Perdas", anchor=False)
        if not sessao.logado():
            st.info("Entre na sua conta para consultar registros de perda.")
            st.page_link(
                "pages/00_Login_Cadastro.py",
                label="Entrar ou criar conta",
                icon=":material/login:",
            )
        else:
            perdas = memoria.listar_registros_perda()
            if perdas:
                st.dataframe(
                    [
                        {
                            "ID": p["id_perda"],
                            "Objeto": p["objeto"],
                            "Local": p["local"],
                            "Usuário": p["usuario"],
                            "Data da perda": p["data_perda"],
                            "Status": p["status"],
                        }
                        for p in perdas
                    ],
                    hide_index=True,
                    width="stretch",
                )
            else:
                st.info("Nenhuma perda registrada.")

with aba_reiv:
    with ui.card("consulta_reivindicacoes"):
        st.subheader("Reivindicações", anchor=False)
        if not sessao.eh_funcionario():
            st.info("Área disponível apenas para funcionários autorizados.")
        else:
            reivindicacoes = memoria.listar_reivindicacoes(
                {
                    "status_analise": (
                        None if status == "Todos" or status not in
                        {"Pendente", "Aprovada", "Recusada"} else status
                    )
                }
            )
            if reivindicacoes:
                st.dataframe(
                    [
                        {
                            "ID": r["id_reivindicacao"],
                            "Objeto": r["objeto"],
                            "Reclamante": r["reclamante"],
                            "Solicitação": r["data_solicitacao"],
                            "Análise": r["status_analise"],
                        }
                        for r in reivindicacoes
                    ],
                    hide_index=True,
                    width="stretch",
                )
            else:
                st.info("Nenhuma reivindicação encontrada.")

with aba_hist:
    with ui.card("consulta_historico"):
        st.subheader("Histórico de status", anchor=False)
        opcoes = {
            f"#{r['id_registro']} — {r['objeto']}": r["id_registro"]
            for r in memoria.listar_registros_encontro()
        }
        if not opcoes:
            st.info("Nenhum registro de encontro para consultar.")
        else:
            escolhido = st.selectbox("Registro", list(opcoes), key="consulta_hist_registro")
            historico = memoria.listar_historico(opcoes[escolhido])
            if historico:
                st.dataframe(
                    [
                        {
                            "De": h["status_anterior"],
                            "Para": h["status_novo"],
                            "Funcionário": h["id_funcionario"] or "—",
                            "Data": h["data_alteracao"],
                        }
                        for h in historico
                    ],
                    hide_index=True,
                    width="stretch",
                )
            else:
                st.info("Sem alterações registradas para este registro.")
