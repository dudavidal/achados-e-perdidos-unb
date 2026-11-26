"""Cadastros auxiliares: categorias, locais e postos de coleta."""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui

TITULO = "Cadastros auxiliares"
DESCRICAO = (
    "Gerencie as categorias de objetos, os locais da universidade e os postos "
    "de coleta usados nos demais formulários."
)

ui.cabecalho(TITULO, DESCRICAO)

aba_categorias, aba_locais, aba_postos = st.tabs(
    ["Categorias", "Locais", "Postos de coleta"]
)

with aba_categorias:
    with ui.cartao("cadastro_categoria"):
        st.subheader("Cadastrar categoria", anchor=False)
        with st.form("form_cadastro_categoria"):
            nome_categoria = st.text_input("Nome da categoria *", key="cat_nome")
            descricao_categoria = st.text_area("Descrição", key="cat_descricao")
            cadastrar = st.form_submit_button(
                "Cadastrar", type="primary", width="stretch", key="cat_salvar"
            )
        if cadastrar:
            ui.validar_e_informar(
                "Cadastro de categoria",
                obrigatorios={"Nome da categoria": nome_categoria},
            )

    with ui.cartao("lista_categorias"):
        st.subheader("Categorias cadastradas", anchor=False)
        if st.button("Consultar", icon=":material/search:", key="cat_consultar"):
            ui.aviso_integracao("Consulta de categorias")
        ui.tabela_vazia(["ID", "Nome", "Descrição"], "Nenhuma categoria carregada.")

    with ui.cartao("edicao_categoria"):
        st.subheader("Editar ou excluir categoria", anchor=False)
        id_categoria = ui.campo_id("ID da categoria", "cat_id", True)
        if st.button("Carregar dados", key="cat_carregar"):
            ui.validar_e_informar(
                "Carregamento da categoria",
                obrigatorios={"ID da categoria": id_categoria},
                numericos={"ID da categoria": id_categoria},
            )
        with st.form("form_edicao_categoria"):
            nome_edicao = st.text_input("Nome da categoria *", key="cat_edit_nome")
            descricao_edicao = st.text_area("Descrição", key="cat_edit_descricao")
            salvar = st.form_submit_button(
                "Salvar alterações", type="primary", width="stretch", key="cat_edit_salvar"
            )
        if salvar:
            ui.validar_e_informar(
                "Edição de categoria",
                obrigatorios={"ID da categoria": id_categoria, "Nome da categoria": nome_edicao},
                numericos={"ID da categoria": id_categoria},
            )
        if ui.confirmar_exclusao("categoria", "Excluir categoria"):
            ui.validar_e_informar(
                "Exclusão de categoria",
                obrigatorios={"ID da categoria": id_categoria},
                numericos={"ID da categoria": id_categoria},
            )

with aba_locais:
    with ui.cartao("cadastro_local"):
        st.subheader("Cadastrar local", anchor=False)
        with st.form("form_cadastro_local"):
            campus = st.text_input("Campus *", key="local_campus")
            bloco_predio = st.text_input("Bloco ou prédio *", key="local_bloco")
            ponto_referencia = st.text_input("Ponto de referência", key="local_referencia")
            cadastrar = st.form_submit_button(
                "Cadastrar", type="primary", width="stretch", key="local_salvar"
            )
        if cadastrar:
            ui.validar_e_informar(
                "Cadastro de local",
                obrigatorios={"Campus": campus, "Bloco ou prédio": bloco_predio},
            )

    with ui.cartao("lista_locais"):
        st.subheader("Locais cadastrados", anchor=False)
        if st.button("Consultar", icon=":material/search:", key="local_consultar"):
            ui.aviso_integracao("Consulta de locais")
        ui.tabela_vazia(
            ["ID", "Campus", "Bloco ou prédio", "Ponto de referência"],
            "Nenhum local carregado.",
        )

    with ui.cartao("edicao_local"):
        st.subheader("Editar ou excluir local", anchor=False)
        id_local = ui.campo_id("ID do local", "local_id", True)
        if st.button("Carregar dados", key="local_carregar"):
            ui.validar_e_informar(
                "Carregamento do local",
                obrigatorios={"ID do local": id_local},
                numericos={"ID do local": id_local},
            )
        with st.form("form_edicao_local"):
            campus_edicao = st.text_input("Campus *", key="local_edit_campus")
            bloco_edicao = st.text_input("Bloco ou prédio *", key="local_edit_bloco")
            referencia_edicao = st.text_input(
                "Ponto de referência", key="local_edit_referencia"
            )
            salvar = st.form_submit_button(
                "Salvar alterações", type="primary", width="stretch", key="local_edit_salvar"
            )
        if salvar:
            ui.validar_e_informar(
                "Edição de local",
                obrigatorios={
                    "ID do local": id_local,
                    "Campus": campus_edicao,
                    "Bloco ou prédio": bloco_edicao,
                },
                numericos={"ID do local": id_local},
            )
        if ui.confirmar_exclusao("local", "Excluir local"):
            ui.validar_e_informar(
                "Exclusão de local",
                obrigatorios={"ID do local": id_local},
                numericos={"ID do local": id_local},
            )

with aba_postos:
    with ui.cartao("cadastro_posto"):
        st.subheader("Cadastrar posto de coleta", anchor=False)
        with st.form("form_cadastro_posto"):
            nome_posto = st.text_input("Nome do posto *", key="posto_nome")
            id_local_posto = ui.campo_id("ID do local", "posto_id_local", True)
            horario = st.text_input("Horário de funcionamento", key="posto_horario")
            telefone = st.text_input("Telefone", key="posto_telefone")
            cadastrar = st.form_submit_button(
                "Cadastrar", type="primary", width="stretch", key="posto_salvar"
            )
        if cadastrar:
            ui.validar_e_informar(
                "Cadastro de posto de coleta",
                obrigatorios={"Nome do posto": nome_posto, "ID do local": id_local_posto},
                numericos={"ID do local": id_local_posto},
            )

    with ui.cartao("lista_postos"):
        st.subheader("Postos de coleta cadastrados", anchor=False)
        campus_filtro = st.text_input("Filtrar por campus", key="posto_filtro_campus")
        if st.button("Consultar", icon=":material/search:", key="posto_consultar"):
            ui.aviso_integracao("Consulta de postos de coleta")
        ui.tabela_vazia(
            ["ID", "Nome", "Local", "Horário", "Telefone"],
            "Nenhum posto de coleta carregado.",
        )

    with ui.cartao("edicao_posto"):
        st.subheader("Editar ou excluir posto de coleta", anchor=False)
        id_posto = ui.campo_id("ID do posto", "posto_id", True)
        if st.button("Carregar dados", key="posto_carregar"):
            ui.validar_e_informar(
                "Carregamento do posto",
                obrigatorios={"ID do posto": id_posto},
                numericos={"ID do posto": id_posto},
            )
        with st.form("form_edicao_posto"):
            nome_edicao = st.text_input("Nome do posto *", key="posto_edit_nome")
            id_local_edicao = ui.campo_id("ID do local", "posto_edit_local", True)
            horario_edicao = st.text_input(
                "Horário de funcionamento", key="posto_edit_horario"
            )
            telefone_edicao = st.text_input("Telefone", key="posto_edit_telefone")
            salvar = st.form_submit_button(
                "Salvar alterações", type="primary", width="stretch", key="posto_edit_salvar"
            )
        if salvar:
            ui.validar_e_informar(
                "Edição de posto de coleta",
                obrigatorios={
                    "ID do posto": id_posto,
                    "Nome do posto": nome_edicao,
                    "ID do local": id_local_edicao,
                },
                numericos={"ID do posto": id_posto, "ID do local": id_local_edicao},
            )
        if ui.confirmar_exclusao("posto", "Excluir posto"):
            ui.validar_e_informar(
                "Exclusão de posto de coleta",
                obrigatorios={"ID do posto": id_posto},
                numericos={"ID do posto": id_posto},
            )
