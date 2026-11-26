"""Telas de reivindicações e devoluções."""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui

TITULO = "Reivindicações e devoluções"
DESCRICAO = (
    "Solicite a devolução de um objeto encontrado, acompanhe a análise e registre "
    "a devolução com seu comprovante."
)

ui.cabecalho(TITULO, DESCRICAO)

aba_solicitar, aba_analisar, aba_devolver, aba_acompanhar = st.tabs(
    ["Solicitar", "Analisar", "Devolver", "Acompanhar"]
)

with aba_solicitar:
    with ui.cartao("solicitar_reivindicacao"):
        st.subheader("Solicitar reivindicação", anchor=False)
        with st.form("form_solicitar_reivindicacao"):
            id_registro = ui.campo_id("ID do registro de encontro", "reiv_registro", True)
            id_reclamante = ui.campo_id("ID do usuário reclamante", "reiv_reclamante", True)
            id_perda = ui.campo_id("ID da perda vinculada (opcional)", "reiv_perda")
            comprovacao = st.text_area(
                "Descrição da comprovação *",
                placeholder="Ex.: modelo, cor, marca e sinais distintivos",
                key="reiv_comprovacao",
            )
            enviar = st.form_submit_button(
                "Enviar solicitação", type="primary", width="stretch", key="reiv_enviar"
            )

        if enviar:
            ui.validar_e_informar(
                "Solicitação de reivindicação",
                obrigatorios={
                    "ID do registro de encontro": id_registro,
                    "ID do usuário reclamante": id_reclamante,
                    "Descrição da comprovação": comprovacao,
                },
                numericos={
                    "ID do registro de encontro": id_registro,
                    "ID do usuário reclamante": id_reclamante,
                    "ID da perda vinculada": id_perda,
                },
            )

with aba_analisar:
    with ui.cartao("analisar_reivindicacao"):
        st.subheader("Analisar reivindicação", anchor=False)
        id_analise = ui.campo_id("ID da reivindicação", "reiv_analise_id", True)
        observacao = st.text_area("Observação da análise", key="reiv_analise_obs")
        col_aprovar, col_recusar = st.columns(2)
        with col_aprovar:
            aprovar = st.button(
                "Aprovar", icon=":material/check:", type="primary", width="stretch",
                key="reiv_aprovar",
            )
        with col_recusar:
            recusar = st.button(
                "Recusar", icon=":material/close:", width="stretch", key="reiv_recusar"
            )

        if aprovar or recusar:
            acao = "Aprovação" if aprovar else "Recusa"
            ui.validar_e_informar(
                f"{acao} de reivindicação",
                obrigatorios={"ID da reivindicação": id_analise},
                numericos={"ID da reivindicação": id_analise},
            )

with aba_devolver:
    with ui.cartao("registrar_devolucao"):
        st.subheader("Registrar devolução", anchor=False)
        st.caption("Cada reivindicação pode gerar no máximo uma devolução.")
        with st.form("form_registrar_devolucao"):
            id_reivindicacao = ui.campo_id(
                "ID da reivindicação aprovada", "dev_reivindicacao", True
            )
            id_responsavel = ui.campo_id(
                "ID do funcionário responsável", "dev_responsavel", True
            )
            descricao = st.text_area("Descrição da devolução", key="dev_descricao")
            registrar = st.form_submit_button(
                "Registrar devolução", type="primary", width="stretch", key="dev_registrar"
            )

        if registrar:
            ui.validar_e_informar(
                "Registro de devolução",
                obrigatorios={
                    "ID da reivindicação aprovada": id_reivindicacao,
                    "ID do funcionário responsável": id_responsavel,
                },
                numericos={
                    "ID da reivindicação aprovada": id_reivindicacao,
                    "ID do funcionário responsável": id_responsavel,
                },
            )

        st.subheader("Comprovante da devolução", anchor=False)
        id_devolucao_anexo = ui.campo_id("ID da devolução", "dev_anexo_id", True)
        arquivo = st.file_uploader(
            "Comprovante (imagem ou PDF)",
            type=["png", "jpg", "jpeg", "pdf"],
            key="dev_anexo_upload",
        )
        if arquivo is not None:
            st.caption(f"Arquivo selecionado: {arquivo.name} (pré-visualização local).")
        if st.button("Anexar comprovante", icon=":material/attach_file:", key="dev_anexar"):
            if arquivo is None:
                st.warning("Selecione um comprovante antes de anexar.")
            else:
                ui.validar_e_informar(
                    "Anexação de comprovante",
                    obrigatorios={"ID da devolução": id_devolucao_anexo},
                    numericos={"ID da devolução": id_devolucao_anexo},
                )

    with ui.cartao("lista_devolucoes"):
        st.subheader("Devoluções registradas", anchor=False)
        ui.tabela_vazia(
            ["ID", "Reivindicação", "Responsável", "Data", "Descrição"],
            "Nenhuma devolução carregada.",
        )

with aba_acompanhar:
    with ui.cartao("acompanhar_reivindicacoes"):
        st.subheader("Acompanhar reivindicações", anchor=False)
        status = st.selectbox(
            "Status da análise", ["Todos"] + ui.STATUS_ANALISE, key="reiv_filtro_status"
        )
        if st.button("Consultar", icon=":material/search:", key="reiv_consultar"):
            ui.aviso_integracao("Consulta de reivindicações")
        ui.tabela_vazia(
            ["ID", "Objeto", "Reclamante", "Solicitação", "Análise", "Comprovação"],
            "Nenhuma reivindicação carregada.",
        )

    with ui.cartao("historico_reivindicacao"):
        st.subheader("Histórico de status", anchor=False)
        id_registro_historico = ui.campo_id(
            "ID do registro de encontro", "reiv_historico_id", True
        )
        if st.button("Consultar histórico", key="reiv_historico_consultar"):
            ui.validar_e_informar(
                "Consulta de histórico",
                obrigatorios={"ID do registro de encontro": id_registro_historico},
                numericos={"ID do registro de encontro": id_registro_historico},
            )
        ui.tabela_vazia(
            ["De", "Para", "Funcionário", "Data"],
            "Nenhuma alteração de status carregada.",
        )
