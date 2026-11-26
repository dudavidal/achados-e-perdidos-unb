"""Telas de objetos: consulta, cadastro, edição, exclusão e fotos."""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui

TITULO = "Objetos"
DESCRICAO = (
    "Consulte, cadastre, edite e exclua objetos e envie fotos. Os dados serão "
    "carregados pela camada de persistência quando integrada."
)

ui.cabecalho(TITULO, DESCRICAO)

aba_consultar, aba_cadastrar,aba_editar, aba_fotos = st.tabs(
    ["Consultar", "Cadastrar", "Editar e excluir", "Fotos"]
)

with aba_consultar:
    with ui.cartao("filtros_objetos"):
        st.subheader("Filtrar objetos", anchor=False)
        col_termo, col_categoria, col_status = st.columns(3)
        with col_termo:
            termo = st.text_input("Título", key="obj_filtro_titulo")
        with col_categoria:
            id_categoria = ui.campo_id("ID da categoria", "obj_filtro_categoria")
        with col_status:
            status = st.selectbox("Status", ["Todos"] + ui.STATUS_OBJETO, key="obj_filtro_status")
        if st.button("Consultar", icon=":material/search:", key="obj_consultar"):
            ui.aviso_integracao("Consulta de objetos")

    with ui.cartao("lista_objetos"):
        st.subheader("Resultados", anchor=False)
        ui.tabela_vazia(
            ["ID", "Título", "Categoria", "Marca", "Cor", "Status", "Cadastro", "Fotos"],
            "Nenhum objeto carregado.",
        )

with aba_cadastrar:
    with ui.cartao("cadastro_objeto"):
        st.subheader("Cadastrar objeto", anchor=False)
        st.caption("A categoria deve ser informada pelo ID cadastrado em Cadastros auxiliares.")
        with st.form("form_cadastro_objeto"):
            titulo = st.text_input("Título *", key="obj_titulo")
            id_categoria_novo = ui.campo_id("ID da categoria", "obj_categoria", True)
            descricao = st.text_area("Descrição", key="obj_descricao")
            col_marca, col_cor = st.columns(2)
            with col_marca:
                marca = st.text_input("Marca", key="obj_marca")
            with col_cor:
                cor = st.text_input("Cor", key="obj_cor")
            status_novo = st.selectbox(
                "Status *", ui.STATUS_OBJETO, key="obj_status"
            )
            cadastrar = st.form_submit_button(
                "Cadastrar", type="primary", width="stretch", key="obj_salvar"
            )

        if cadastrar:
            ui.validar_e_informar(
                "Cadastro de objeto",
                obrigatorios={"Título": titulo, "ID da categoria": id_categoria_novo, "Status": status_novo},
                numericos={"ID da categoria": id_categoria_novo},
            )

with aba_editar:
    with ui.cartao("edicao_objeto"):
        st.subheader("Editar ou excluir objeto", anchor=False)
        id_objeto = ui.campo_id("ID do objeto", "obj_id", True)
        if st.button("Carregar dados", key="obj_carregar"):
            ui.validar_e_informar(
                "Carregamento do objeto",
                obrigatorios={"ID do objeto": id_objeto},
                numericos={"ID do objeto": id_objeto},
            )
        with st.form("form_edicao_objeto"):
            titulo_edicao = st.text_input("Título *", key="obj_edit_titulo")
            id_categoria_edicao = ui.campo_id("ID da categoria", "obj_edit_categoria", True)
            descricao_edicao = st.text_area("Descrição", key="obj_edit_descricao")
            col_marca_edicao, col_cor_edicao = st.columns(2)
            with col_marca_edicao:
                marca_edicao = st.text_input("Marca", key="obj_edit_marca")
            with col_cor_edicao:
                cor_edicao = st.text_input("Cor", key="obj_edit_cor")
            status_edicao = st.selectbox(
                "Status *", ui.STATUS_OBJETO, key="obj_edit_status"
            )
            salvar = st.form_submit_button(
                "Salvar alterações", type="primary", width="stretch", key="obj_edit_salvar"
            )

        if salvar:
            ui.validar_e_informar(
                "Edição de objeto",
                obrigatorios={
                    "ID do objeto": id_objeto,
                    "Título": titulo_edicao,
                    "ID da categoria": id_categoria_edicao,
                    "Status": status_edicao,
                },
                numericos={
                    "ID do objeto": id_objeto,
                    "ID da categoria": id_categoria_edicao,
                },
            )
        st.caption(
            "A exclusão pode ser restrita pelo banco quando existirem registros "
            "ou anexos vinculados ao objeto."
        )
        if ui.confirmar_exclusao("objeto", "Excluir objeto"):
            ui.validar_e_informar(
                "Exclusão de objeto",
                obrigatorios={"ID do objeto": id_objeto},
                numericos={"ID do objeto": id_objeto},
            )

with aba_fotos:
    with ui.cartao("fotos_objeto"):
        st.subheader("Fotos do objeto", anchor=False)
        id_objeto_foto = ui.campo_id("ID do objeto", "obj_foto_id", True)
        arquivo = st.file_uploader(
            "Selecione uma imagem",
            type=["png", "jpg", "jpeg", "webp"],
            key="obj_foto_upload",
        )
        if arquivo is not None:
            st.image(arquivo, caption=arquivo.name, width=280)
            st.caption("Pré-visualização local. O arquivo ainda não foi enviado.")
        else:
            st.caption("Nenhum arquivo selecionado.")

        if st.button("Enviar foto", icon=":material/upload:", key="obj_foto_enviar"):
            if arquivo is None:
                st.warning("Selecione uma imagem antes de enviar.")
            else:
                ui.validar_e_informar(
                    "Envio de foto",
                    obrigatorios={"ID do objeto": id_objeto_foto},
                    numericos={"ID do objeto": id_objeto_foto},
                )

        st.subheader("Fotos cadastradas", anchor=False)
        ui.tabela_vazia(["ID", "Arquivo", "Tipo"], "Nenhuma foto carregada.")
