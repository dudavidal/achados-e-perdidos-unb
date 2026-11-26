"""Telas de usuários (entidade Usuario) e vínculo de funcionários."""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui

TITULO = "Usuários e funcionários"
DESCRICAO = (
    "Cadastre e consulte usuários da entidade Usuario e gerencie o vínculo de "
    "funcionários com os postos de coleta."
)

ui.cabecalho(TITULO, DESCRICAO)

aba_usuarios, aba_funcionarios = st.tabs(["Usuários", "Funcionários"])

with aba_usuarios:
    with ui.cartao("consulta_usuarios"):
        st.subheader("Consultar usuários", anchor=False)
        col_nome, col_email, col_tipo = st.columns(3)
        with col_nome:
            filtro_nome = st.text_input("Nome", key="usr_filtro_nome")
        with col_email:
            filtro_email = st.text_input("E-mail", key="usr_filtro_email")
        with col_tipo:
            filtro_tipo = st.selectbox(
                "Tipo de usuário",
                ["Todos"] + ui.TIPOS_USUARIO,
                key="usr_filtro_tipo",
            )
        if st.button("Consultar", icon=":material/search:", key="usr_consultar"):
            ui.aviso_integracao("Consulta de usuários")
        ui.tabela_vazia(
            ["ID", "Nome", "CPF", "E-mail", "Telefone", "Tipo"],
            "Nenhum usuário carregado.",
        )

    with ui.cartao("cadastro_usuario"):
        st.subheader("Cadastrar usuário", anchor=False)
        st.caption(
            "Cadastro da entidade Usuario. Não é cadastro de conta nem de senha: "
            "a autenticação não faz parte desta interface."
        )
        with st.form("form_cadastro_usuario"):
            nome = st.text_input("Nome completo *", key="usr_nome")
            cpf = st.text_input("CPF", placeholder="Somente números", key="usr_cpf")
            email = st.text_input("E-mail *", key="usr_email")
            telefone = st.text_input("Telefone", key="usr_telefone")
            tipo = st.selectbox("Tipo de usuário *", ui.TIPOS_USUARIO, key="usr_tipo")
            salvar = st.form_submit_button(
                "Cadastrar", type="primary", width="stretch", key="usr_salvar"
            )

        if salvar:
            ui.validar_e_informar(
                "Cadastro de usuário",
                obrigatorios={"Nome completo": nome, "E-mail": email, "Tipo de usuário": tipo},
                numericos={"CPF": cpf},
            )

    with ui.cartao("edicao_usuario"):
        st.subheader("Editar ou excluir usuário", anchor=False)
        id_usuario = ui.campo_id("ID do usuário", "usr_id", obrigatorio=True)
        if st.button("Carregar dados", key="usr_carregar"):
            ui.validar_e_informar(
                "Carregamento do usuário",
                obrigatorios={"ID do usuário": id_usuario},
                numericos={"ID do usuário": id_usuario},
            )
        with st.form("form_edicao_usuario"):
            nome_edicao = st.text_input("Nome completo *", key="usr_edit_nome")
            cpf_edicao = st.text_input("CPF", key="usr_edit_cpf")
            email_edicao = st.text_input("E-mail *", key="usr_edit_email")
            telefone_edicao = st.text_input("Telefone", key="usr_edit_telefone")
            tipo_edicao = st.selectbox(
                "Tipo de usuário *", ui.TIPOS_USUARIO, key="usr_edit_tipo"
            )
            salvar_edicao = st.form_submit_button(
                "Salvar alterações", type="primary", width="stretch", key="usr_edit_salvar"
            )

        if salvar_edicao:
            ui.validar_e_informar(
                "Edição de usuário",
                obrigatorios={
                    "ID do usuário": id_usuario,
                    "Nome completo": nome_edicao,
                    "E-mail": email_edicao,
                    "Tipo de usuário": tipo_edicao,
                },
                numericos={"ID do usuário": id_usuario, "CPF": cpf_edicao},
            )
        if ui.confirmar_exclusao("usuario", "Excluir usuário"):
            ui.validar_e_informar(
                "Exclusão de usuário",
                obrigatorios={"ID do usuário": id_usuario},
                numericos={"ID do usuário": id_usuario},
            )

with aba_funcionarios:
    with ui.cartao("vinculo_funcionario"):
        st.subheader("Vincular funcionário", anchor=False)
        st.caption("O vínculo usa os IDs de usuário e de posto já cadastrados.")
        with st.form("form_vinculo_funcionario"):
            id_usuario_func = ui.campo_id("ID do usuário", "func_id_usuario", True)
            id_posto_func = ui.campo_id("ID do posto de coleta", "func_id_posto", True)
            matricula = st.text_input("Matrícula do servidor *", key="func_matricula")
            cargo = st.text_input("Cargo *", key="func_cargo")
            vincular = st.form_submit_button(
                "Vincular", type="primary", width="stretch", key="func_vincular"
            )

        if vincular:
            ui.validar_e_informar(
                "Vínculo de funcionário",
                obrigatorios={
                    "ID do usuário": id_usuario_func,
                    "ID do posto de coleta": id_posto_func,
                    "Matrícula do servidor": matricula,
                    "Cargo": cargo,
                },
                numericos={
                    "ID do usuário": id_usuario_func,
                    "ID do posto de coleta": id_posto_func,
                },
            )

    with ui.cartao("lista_funcionarios"):
        st.subheader("Funcionários vinculados", anchor=False)
        if st.button("Consultar funcionários", key="func_consultar"):
            ui.aviso_integracao("Consulta de funcionários")
        ui.tabela_vazia(
            ["ID", "Usuário", "Posto", "Matrícula", "Cargo"],
            "Nenhum funcionário carregado.",
        )

    with ui.cartao("edicao_funcionario"):
        st.subheader("Editar ou excluir vínculo", anchor=False)
        id_funcionario = ui.campo_id("ID do funcionário", "func_id", True)
        if st.button("Carregar dados", key="func_carregar"):
            ui.validar_e_informar(
                "Carregamento do vínculo",
                obrigatorios={"ID do funcionário": id_funcionario},
                numericos={"ID do funcionário": id_funcionario},
            )
        with st.form("form_edicao_funcionario"):
            id_usuario_edicao = ui.campo_id("ID do usuário", "func_edit_usuario", True)
            id_posto_edicao = ui.campo_id("ID do posto", "func_edit_posto", True)
            matricula_edicao = st.text_input("Matrícula do servidor *", key="func_edit_matricula")
            cargo_edicao = st.text_input("Cargo *", key="func_edit_cargo")
            salvar_edicao = st.form_submit_button(
                "Salvar alterações", type="primary", width="stretch", key="func_edit_salvar"
            )

        if salvar_edicao:
            ui.validar_e_informar(
                "Edição do vínculo",
                obrigatorios={
                    "ID do funcionário": id_funcionario,
                    "ID do usuário": id_usuario_edicao,
                    "ID do posto": id_posto_edicao,
                    "Matrícula do servidor": matricula_edicao,
                    "Cargo": cargo_edicao,
                },
                numericos={
                    "ID do funcionário": id_funcionario,
                    "ID do usuário": id_usuario_edicao,
                    "ID do posto": id_posto_edicao,
                },
            )
        if ui.confirmar_exclusao("funcionario", "Excluir vínculo"):
            ui.validar_e_informar(
                "Exclusão do vínculo",
                obrigatorios={"ID do funcionário": id_funcionario},
                numericos={"ID do funcionário": id_funcionario},
            )
