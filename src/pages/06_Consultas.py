"""Consultas, histórico de status e relatórios (somente interface)."""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui

TITULO = "Consultas"
DESCRICAO = (
    "Filtre registros, acompanhe o histórico de status e prepare relatórios. "
    "Os resultados serão exibidos após a integração com a camada de persistência."
)

ui.cabecalho(TITULO, DESCRICAO)

aba_consultas, aba_historico, aba_relatorios = st.tabs(
    ["Consultas", "Histórico de status", "Relatórios"]
)

with aba_consultas:
    with ui.cartao("filtros_consultas"):
        st.subheader("Filtros", anchor=False)
        col_termo, col_categoria, col_status = st.columns(3)
        with col_termo:
            termo = st.text_input("Termo no título", key="consulta_termo")
        with col_categoria:
            id_categoria = ui.campo_id("ID da categoria", "consulta_categoria")
        with col_status:
            status = st.selectbox(
                "Status do objeto", ["Todos"] + ui.STATUS_OBJETO, key="consulta_status"
            )
        col_inicial, col_final, col_botao = st.columns([1, 1, 1])
        with col_inicial:
            data_inicial = st.date_input("De", value=None, key="consulta_data_inicial")
        with col_final:
            data_final = st.date_input("Até", value=None, key="consulta_data_final")
        with col_botao:
            st.write("")
            if st.button("Consultar", icon=":material/search:", key="consulta_buscar"):
                ui.aviso_integracao("Consulta de registros")

    with ui.cartao("resultado_objetos"):
        st.subheader("Objetos", anchor=False)
        ui.tabela_vazia(
            ["ID", "Título", "Categoria", "Marca", "Cor", "Status", "Cadastro"],
            "Nenhum objeto carregado.",
        )

    with ui.cartao("resultado_encontros"):
        st.subheader("Encontros", anchor=False)
        ui.tabela_vazia(
            ["ID", "Objeto", "Posto", "Quem encontrou", "Recebeu", "Status"],
            "Nenhum encontro carregado.",
        )

    with ui.cartao("resultado_perdas"):
        st.subheader("Perdas", anchor=False)
        ui.tabela_vazia(
            ["ID", "Objeto", "Local", "Usuário", "Data da perda", "Status"],
            "Nenhuma perda carregada.",
        )

    with ui.cartao("resultado_reivindicacoes"):
        st.subheader("Reivindicações", anchor=False)
        ui.tabela_vazia(
            ["ID", "Objeto", "Reclamante", "Solicitação", "Análise"],
            "Nenhuma reivindicação carregada.",
        )

with aba_historico:
    with ui.cartao("consulta_historico"):
        st.subheader("Histórico de status", anchor=False)
        id_registro = ui.campo_id("ID do registro de encontro", "hist_registro", True)
        if st.button("Consultar histórico", key="hist_consultar"):
            ui.validar_e_informar(
                "Consulta de histórico",
                obrigatorios={"ID do registro de encontro": id_registro},
                numericos={"ID do registro de encontro": id_registro},
            )
        ui.tabela_vazia(
            ["De", "Para", "Funcionário", "Data"],
            "Nenhuma alteração de status carregada.",
        )
        st.caption(
            "As alterações de status são registradas pela camada de persistência; "
            "esta tela apenas as apresenta."
        )

with aba_relatorios:
    with ui.cartao("gerar_relatorio"):
        st.subheader("Relatórios", anchor=False)
        tipo = st.selectbox(
            "Tipo de relatório",
            [
                "Objetos por status",
                "Objetos por categoria",
                "Encontros por posto de coleta",
                "Perdas por local",
                "Reivindicações por análise",
            ],
            key="relatorio_tipo",
        )
        col_inicial, col_final = st.columns(2)
        with col_inicial:
            st.date_input("De", value=None, key="relatorio_inicial")
        with col_final:
            st.date_input("Até", value=None, key="relatorio_final")
        if st.button("Gerar relatório", icon=":material/bar_chart:", key="relatorio_gerar"):
            ui.aviso_integracao(f"Geração do relatório: {tipo}")
        st.download_button(
            "Exportar CSV",
            data="",
            file_name="relatorio.csv",
            disabled=True,
            help="Disponível após a integração com o banco de dados.",
            key="relatorio_exportar",
        )
        ui.tabela_vazia(
            ["Indicador", "Quantidade", "Período"],
            "Nenhum relatório gerado.",
        )
