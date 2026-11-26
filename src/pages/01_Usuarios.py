"""Gerenciamento de usuários e vínculo de funcionários (área restrita)."""

from pathlib import Path
import sys

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import sessao
import ui
from repositories import memoria

TITULO = "Usuários"
DESCRICAO = "Consulte usuários cadastrados e vincule funcionários aos postos de coleta."

ui.configurar(TITULO, DESCRICAO, ":material/groups:")
ui.navegacao()
ui.cabecalho(TITULO, DESCRICAO)

sessao.exigir_funcionario()


def opcoes_usuarios() -> dict[str, int]:
    return {
        f"{u['nome']} — {u['email']}": u["id_usuario"]
        for u in memoria.listar_usuarios()
    }


with ui.card("lista_usuarios"):
    st.subheader("Usuários cadastrados", anchor=False)
    usuarios = memoria.listar_usuarios()
    if usuarios:
        st.dataframe(
            [
                {
                    "ID": u["id_usuario"],
                    "Nome": u["nome"],
                    "E-mail": u["email"],
                    "CPF": u["cpf"] or "—",
                    "Telefone": u["telefone"] or "—",
                    "Tipo": u["tipo_usuario"],
                }
                for u in usuarios
            ],
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("Nenhum usuário cadastrado.")


col_novo, col_vinculo = st.columns(2)

with col_novo:
    with ui.card("novo_usuario"):
        st.subheader("Novo usuário", anchor=False)
        st.caption(
            "O esquema atual não possui coluna de senha; a autenticação definitiva "
            "depende da equipe de banco de dados."
        )
        with st.form("form_novo_usuario"):
            nome = st.text_input("Nome completo", key="usr_nome")
            cpf = st.text_input("CPF (opcional)", key="usr_cpf")
            email = st.text_input("E-mail", key="usr_email")
            telefone = st.text_input("Telefone (opcional)", key="usr_telefone")
            tipo = st.selectbox(
                "Tipo de usuário",
                ["Aluno", "Servidor", "Funcionário", "Visitante"],
                key="usr_tipo",
            )
            salvar = st.form_submit_button("Cadastrar usuário", key="usr_salvar")

        if salvar:
            try:
                memoria.criar_usuario(
                    {
                        "nome": nome,
                        "cpf": cpf,
                        "email": email,
                        "telefone": telefone,
                        "tipo_usuario": tipo,
                    }
                )
                st.success("Usuário cadastrado.")
                st.rerun()
            except ValueError as erro:
                st.error(str(erro))

with col_vinculo:
    with ui.card("novo_funcionario"):
        st.subheader("Vincular funcionário", anchor=False)
        vinculados = {f["id_usuario"] for f in memoria.listar_funcionarios()}
        disponiveis = {
            rotulo: id_usuario
            for rotulo, id_usuario in opcoes_usuarios().items()
            if id_usuario not in vinculados
        }
        postos = {
            f"{p['nome_posto']} — {p['campus']}": p["id_posto"]
            for p in memoria.listar_postos()
        }

        with st.form("form_vincular_funcionario"):
            if disponiveis:
                escolhido = st.selectbox("Usuário", list(disponiveis), key="func_usuario")
            else:
                escolhido = None
                st.caption("Todos os usuários já estão vinculados.")
            posto = st.selectbox("Posto de coleta", list(postos), key="func_posto")
            matricula = st.text_input("Matrícula do servidor", key="func_matricula")
            cargo = st.text_input("Cargo", value="Atendente", key="func_cargo")
            vincular = st.form_submit_button("Vincular", key="func_vincular")

        if vincular:
            try:
                memoria.criar_funcionario(
                    {
                        "id_usuario": disponiveis[escolhido],
                        "id_posto": postos[posto],
                        "matricula_servidor": matricula,
                        "cargo": cargo,
                    }
                )
                st.success("Funcionário vinculado.")
                st.rerun()
            except (ValueError, KeyError) as erro:
                st.error(str(erro))


with ui.card("lista_funcionarios"):
    st.subheader("Funcionários", anchor=False)
    funcionarios = memoria.listar_funcionarios_detalhados()
    if funcionarios:
        st.dataframe(
            [
                {
                    "ID": f["id_funcionario"],
                    "Nome": f["nome"],
                    "Posto": f["posto"],
                    "Matrícula": f["matricula_servidor"],
                    "Cargo": f["cargo"],
                }
                for f in funcionarios
            ],
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("Nenhum funcionário vinculado.")
