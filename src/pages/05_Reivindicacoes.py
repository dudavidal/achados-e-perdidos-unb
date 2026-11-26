"""Solicitação, acompanhamento e análise de reivindicações."""

from pathlib import Path
import sys

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import sessao
import ui
from repositories import memoria

TITULO = "Reivindicações"
DESCRICAO = "Solicite a devolução de um objeto encontrado e acompanhe a análise da solicitação."

ui.configurar(TITULO, DESCRICAO, ":material/assignment:")
ui.navegacao()
ui.cabecalho(TITULO, DESCRICAO)

sessao.exigir_login()

id_usuario = sessao.usuario_atual()["id_usuario"]
funcionario = memoria.buscar_funcionario_por_usuario(id_usuario)

with ui.card("solicitar_reivindicacao"):
    st.subheader("Solicitar reivindicação", anchor=False)
    registros = memoria.listar_registros_encontro()
    perdas = [
        p
        for p in memoria.listar_registros_perda()
        if p["id_usuario"] == id_usuario
    ]
    opcoes_registro = {
        f"#{r['id_registro']} — {r['objeto']} ({r['posto']})": r["id_registro"]
        for r in registros
    }
    opcoes_perda = {
        f"#{p['id_perda']} — {p['objeto']}": p["id_perda"] for p in perdas
    }

    with st.form("form_reivindicacao"):
        if not opcoes_registro:
            st.warning("Não há encontros registrados para reivindicar.")
            registro_escolhido = None
        else:
            registro_escolhido = st.selectbox(
                "Objeto encontrado *", list(opcoes_registro), key="reiv_registro"
            )
        opcoes_perda_completa = ["Nenhuma"] + list(opcoes_perda)
        perda_escolhida = st.selectbox(
            "Vincular à minha perda (opcional)", opcoes_perda_completa, key="reiv_perda"
        )
        comprovacao = st.text_area(
            "Descrição da comprovação *",
            placeholder="Ex.: foto da capa, modelo, cor e sinais distintivos",
            key="reiv_comprovacao",
        )
        enviar = st.form_submit_button("Enviar solicitação", key="reiv_enviar")

    if enviar:
        try:
            memoria.criar_reivindicacao(
                {
                    "id_registro": opcoes_registro[registro_escolhido],
                    "id_usuario_reclamante": id_usuario,
                    "id_perda": (
                        opcoes_perda[perda_escolhida]
                        if perda_escolhida != "Nenhuma"
                        else None
                    ),
                    "descricao_comprovacao": comprovacao,
                }
            )
            st.success("Solicitação enviada.")
            st.rerun()
        except (ValueError, KeyError) as erro:
            st.error(str(erro))

with ui.card("lista_reivindicacoes"):
    st.subheader("Acompanhamento", anchor=False)
    status_filtro = st.selectbox(
        "Status da análise",
        ["Todos", "Pendente", "Aprovada", "Recusada"],
        key="reiv_filtro_status",
    )
    todas = memoria.listar_reivindicacoes(
        {"status_analise": None if status_filtro == "Todos" else status_filtro}
    )
    visiveis = (
        todas
        if funcionario
        else [r for r in todas if r["id_usuario_reclamante"] == id_usuario]
    )
    if visiveis:
        st.dataframe(
            [
                {
                    "ID": r["id_reivindicacao"],
                    "Objeto": r["objeto"],
                    "Reclamante": r["reclamante"],
                    "Solicitação": r["data_solicitacao"],
                    "Análise": r["status_analise"],
                    "Comprovação": r["descricao_comprovacao"],
                }
                for r in visiveis
            ],
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("Nenhuma reivindicação encontrada.")

if funcionario:
    with ui.card("analise_reivindicacao"):
        st.subheader("Análise (funcionário)", anchor=False)
        pendentes = memoria.listar_reivindicacoes({"status_analise": "Pendente"})
        opcoes_pendentes = {
            f"#{r['id_reivindicacao']} — {r['objeto']} ({r['reclamante']})": r[
                "id_reivindicacao"
            ]
            for r in pendentes
        }
        with st.form("form_analise_reivindicacao"):
            if opcoes_pendentes:
                escolhida = st.selectbox(
                    "Reivindicação pendente", list(opcoes_pendentes), key="analise_alvo"
                )
            else:
                escolhida = None
                st.caption("Não há solicitações pendentes.")
            observacao = st.text_area("Observação", key="analise_observacao")
            aprovar = st.form_submit_button("Aprovar", key="analise_aprovar")
            recusar = st.form_submit_button("Recusar", key="analise_recusar")

        if (aprovar or recusar) and escolhida:
            try:
                memoria.decidir_reivindicacao(
                    opcoes_pendentes[escolhida],
                    aprovado=aprovar,
                    id_funcionario=funcionario["id_funcionario"],
                    observacao=observacao,
                )
                st.success(
                    "Reivindicação aprovada." if aprovar else "Reivindicação recusada."
                )
                st.rerun()
            except ValueError as erro:
                st.error(str(erro))

with ui.card("historico_status"):
    st.subheader("Histórico de status", anchor=False)
    opcoes_historico = {
        f"#{r['id_registro']} — {r['objeto']}": r["id_registro"]
        for r in memoria.listar_registros_encontro()
    }
    if opcoes_historico:
        escolhido = st.selectbox(
            "Registro de encontro", list(opcoes_historico), key="hist_status_registro"
        )
        historico = memoria.listar_historico(opcoes_historico[escolhido])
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
            st.caption("Sem alterações registradas.")
    else:
        st.caption("Sem registros para consultar.")
