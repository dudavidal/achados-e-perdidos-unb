"""Formulários de registro de objetos encontrados e perdidos."""

from datetime import date
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui

TITULO = "Registros"
DESCRICAO = (
    "Registre objetos encontrados em um posto de coleta e objetos perdidos, "
    "informando os dados de cada situação."
)

ui.cabecalho(TITULO, DESCRICAO)

aba_encontro, aba_perda, aba_consulta = st.tabs(
    ["Objeto encontrado", "Objeto perdido", "Consultar registros"]
)

with aba_encontro:
    with ui.cartao("registro_encontro"):
        st.subheader("Registrar encontro", anchor=False)
        st.caption(
            "A entrega anônima é permitida: nesse caso, nenhum usuário é associado "
            "a quem encontrou o objeto."
        )
        with st.form("form_registro_encontro"):
            st.subheader("Dados do objeto", anchor=False)
            titulo = st.text_input("Título *", key="enc_titulo")
            id_categoria = ui.campo_id("ID da categoria", "enc_categoria", True)
            descricao = st.text_area("Descrição", key="enc_descricao")
            col_marca, col_cor = st.columns(2)
            with col_marca:
                marca = st.text_input("Marca", key="enc_marca")
            with col_cor:
                cor = st.text_input("Cor", key="enc_cor")

            st.divider()
            st.subheader("Entrega", anchor=False)
            id_posto = ui.campo_id("ID do posto de coleta", "enc_posto", True)
            id_funcionario = ui.campo_id(
                "ID do funcionário que recebeu", "enc_funcionario", True
            )
            local_exato = st.text_input("Local exato onde foi encontrado", key="enc_local")
            anonimo = st.checkbox(
                "Entrega anônima (não registrar quem encontrou)",
                value=True,
                key="enc_anonimo",
            )
            id_encontrou = ""
            if not anonimo:
                id_encontrou = ui.campo_id(
                    "ID de quem encontrou", "enc_usuario_encontrou", True
                )
            registrar = st.form_submit_button(
                "Registrar encontro", type="primary", width="stretch", key="enc_registrar"
            )

        if registrar:
            obrigatorios = {
                "Título": titulo,
                "ID da categoria": id_categoria,
                "ID do posto de coleta": id_posto,
                "ID do funcionário que recebeu": id_funcionario,
            }
            numericos = {
                "ID da categoria": id_categoria,
                "ID do posto de coleta": id_posto,
                "ID do funcionário que recebeu": id_funcionario,
            }
            if not anonimo:
                obrigatorios["ID de quem encontrou"] = id_encontrou
                numericos["ID de quem encontrou"] = id_encontrou
            ui.validar_e_informar(
                "Registro de encontro", obrigatorios=obrigatorios, numericos=numericos
            )

with aba_perda:
    with ui.cartao("registro_perda"):
        st.subheader("Registrar perda", anchor=False)
        with st.form("form_registro_perda"):
            titulo_perda = st.text_input("Título do objeto *", key="perda_titulo")
            id_categoria_perda = ui.campo_id("ID da categoria", "perda_categoria", True)
            descricao_perda = st.text_area("Descrição", key="perda_descricao")
            col_marca_perda, col_cor_perda = st.columns(2)
            with col_marca_perda:
                marca_perda = st.text_input("Marca", key="perda_marca")
            with col_cor_perda:
                cor_perda = st.text_input("Cor", key="perda_cor")

            st.divider()
            id_usuario = ui.campo_id("ID do usuário que perdeu", "perda_usuario", True)
            col_local, col_data = st.columns(2)
            with col_local:
                id_local = ui.campo_id("ID do local", "perda_local", True)
            with col_data:
                data_perda = st.date_input("Data da perda *", value=date.today(), key="perda_data")
            observacao = st.text_area("Observações", key="perda_observacao")
            registrar_perda = st.form_submit_button(
                "Registrar perda", type="primary", width="stretch", key="perda_registrar"
            )

        if registrar_perda:
            ui.validar_e_informar(
                "Registro de perda",
                obrigatorios={
                    "Título do objeto": titulo_perda,
                    "ID da categoria": id_categoria_perda,
                    "ID do usuário que perdeu": id_usuario,
                    "ID do local": id_local,
                    "Data da perda": data_perda,
                },
                numericos={
                    "ID da categoria": id_categoria_perda,
                    "ID do usuário que perdeu": id_usuario,
                    "ID do local": id_local,
                },
            )

with aba_consulta:
    with ui.cartao("filtro_registros"):
        st.subheader("Filtrar registros", anchor=False)
        col_termo, col_status, col_periodo = st.columns(3)
        with col_termo:
            termo = st.text_input("Título do objeto", key="reg_filtro_titulo")
        with col_status:
            status = st.selectbox(
                "Status do objeto", ["Todos"] + ui.STATUS_OBJETO, key="reg_filtro_status"
            )
        with col_periodo:
            data_inicial = st.date_input("De", value=None, key="reg_data_inicial")
        if st.button("Consultar", icon=":material/search:", key="reg_consultar"):
            ui.aviso_integracao("Consulta de registros")

    with ui.cartao("lista_encontros"):
        st.subheader("Encontros", anchor=False)
        ui.tabela_vazia(
            ["ID", "Objeto", "Posto", "Quem encontrou", "Recebeu", "Entrega", "Status"],
            "Nenhum encontro carregado.",
        )

    with ui.cartao("lista_perdas"):
        st.subheader("Perdas", anchor=False)
        ui.tabela_vazia(
            ["ID", "Objeto", "Local", "Usuário", "Data da perda", "Status"],
            "Nenhuma perda carregada.",
        )
