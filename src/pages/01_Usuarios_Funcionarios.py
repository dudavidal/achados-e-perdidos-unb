"""CRUD de Usuário (exemplo) e CRUD do vínculo de funcionários."""

from pathlib import Path
import sys

from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui
from services import funcionario_service, usuario_service
from services.comum import mensagem_erro_banco

TITULO = "Usuários e funcionários"
DESCRICAO = (
    "Cadastre e consulte usuários da entidade Usuario e gerencie o vínculo de "
    "funcionários com os postos de coleta."
)

COLUNAS_USUARIO = ["ID", "Nome", "CPF", "E-mail", "Telefone", "Tipo"]
CHAVES_EDICAO = (
    "usr_edit_nome",
    "usr_edit_cpf",
    "usr_edit_email",
    "usr_edit_telefone",
    "usr_edit_tipo",
)


def linhas_usuario(usuarios: list[Any]) -> list[dict[str, Any]]:
    """Formata objetos Usuario para a tabela."""
    return [
        {
            "ID": usuario.id_usuario,
            "Nome": usuario.nome,
            "CPF": usuario.cpf or "",
            "E-mail": usuario.email,
            "Telefone": usuario.telefone or "",
            "Tipo": usuario.tipo_usuario,
        }
        for usuario in usuarios
    ]


def mostrar_usuarios(linhas: list[dict[str, Any]]) -> None:
    if not linhas:
        ui.tabela_vazia(COLUNAS_USUARIO, "Nenhum usuário encontrado.")
        return
    st.dataframe(linhas, hide_index=True, width="stretch")
    st.caption(f"{len(linhas)} usuário(s) encontrado(s).")


def erro_banco(acao: str, erro: Exception) -> None:
    st.error(f"Não foi possível {acao} no banco: {erro}")


def executar(acao, funcao, *args):
    """Usado na aba Funcionários: chama o service e mostra o erro na tela.

    Devolve None se der erro. Mesmo padrão de pages/05_Cadastros_Auxiliares.py.
    """
    try:
        return funcao(*args)
    except ValueError as erro:
        st.warning(str(erro))
    except Exception as erro:
        st.error(f"Não foi possível {acao}: {mensagem_erro_banco(erro)}")
    return None


ui.cabecalho(TITULO, DESCRICAO)

aba_usuarios, aba_funcionarios = st.tabs(["Usuários", "Funcionários"])

with aba_usuarios:
    st.caption(
        "Exemplo de CRUD completo: tela → serviço → repositório → MySQL. "
        "Serve de modelo para as outras entidades."
    )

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
                ["Todos"] + list(ui.TIPOS_USUARIO),
                key="usr_filtro_tipo",
            )

        linhas: list[dict[str, Any]] = []
        if st.button("Consultar", icon=":material/search:", key="usr_consultar"):
            try:
                usuarios = usuario_service.listar(
                    {
                        "nome": filtro_nome,
                        "email": filtro_email,
                        "tipo_usuario": (
                            "" if filtro_tipo == "Todos" else filtro_tipo
                        ),
                    }
                )
                linhas = linhas_usuario(usuarios)
            except Exception as erro:
                erro_banco("consultar", erro)
        mostrar_usuarios(linhas)

    with ui.cartao("cadastro_usuario"):
        st.subheader("Cadastrar usuário", anchor=False)
        st.caption("Cadastro da entidade Usuario. Não é conta nem senha.")
        with st.form("form_cadastro_usuario"):
            nome = st.text_input("Nome completo *", key="usr_nome")
            cpf = st.text_input("CPF", placeholder="11 números", key="usr_cpf")
            email = st.text_input("E-mail *", key="usr_email")
            telefone = st.text_input("Telefone", key="usr_telefone")
            tipo = st.selectbox(
                "Tipo de usuário *", list(ui.TIPOS_USUARIO), key="usr_tipo"
            )
            salvar = st.form_submit_button(
                "Cadastrar", type="primary", width="stretch", key="usr_salvar"
            )

        if salvar:
            try:
                id_novo = usuario_service.criar(
                    {
                        "nome": nome,
                        "cpf": cpf,
                        "email": email,
                        "telefone": telefone,
                        "tipo_usuario": tipo,
                    }
                )
                st.success(f"Usuário cadastrado com o ID {id_novo}.")
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("cadastrar", erro)

    with ui.cartao("edicao_usuario"):
        st.subheader("Editar usuário", anchor=False)
        id_usuario = ui.campo_id("ID do usuário", "usr_id", obrigatorio=True)

        if st.button("Carregar dados", key="usr_carregar"):
            try:
                usuario = usuario_service.buscar(id_usuario)
                if usuario is None:
                    st.warning("Nenhum usuário encontrado com esse ID.")
                else:
                    for chave in CHAVES_EDICAO:
                        st.session_state.pop(chave, None)
                    st.session_state["usuario_em_edicao"] = usuario.to_dict()
                    st.info("Dados carregados. Altere os campos e salve.")
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("carregar o usuário", erro)

        usuario_edicao = st.session_state.get("usuario_em_edicao", {})
        opcoes_tipo = list(ui.TIPOS_USUARIO)
        tipo_atual = usuario_edicao.get("tipo_usuario") or opcoes_tipo[0]
        indice_tipo = (
            opcoes_tipo.index(tipo_atual) if tipo_atual in opcoes_tipo else 0
        )

        with st.form("form_edicao_usuario"):
            nome_edicao = st.text_input(
                "Nome completo *",
                value=usuario_edicao.get("nome", ""),
                key="usr_edit_nome",
            )
            cpf_edicao = st.text_input(
                "CPF", value=usuario_edicao.get("cpf") or "", key="usr_edit_cpf"
            )
            email_edicao = st.text_input(
                "E-mail *", value=usuario_edicao.get("email", ""), key="usr_edit_email"
            )
            telefone_edicao = st.text_input(
                "Telefone",
                value=usuario_edicao.get("telefone") or "",
                key="usr_edit_telefone",
            )
            tipo_edicao = st.selectbox(
                "Tipo de usuário *",
                opcoes_tipo,
                index=indice_tipo,
                key="usr_edit_tipo",
            )
            salvar_edicao = st.form_submit_button(
                "Salvar alterações",
                type="primary",
                width="stretch",
                key="usr_edit_salvar",
            )

        if salvar_edicao:
            try:
                atualizado = usuario_service.atualizar(
                    id_usuario,
                    {
                        "nome": nome_edicao,
                        "cpf": cpf_edicao,
                        "email": email_edicao,
                        "telefone": telefone_edicao,
                        "tipo_usuario": tipo_edicao,
                    },
                )
                if atualizado:
                    st.success("Dados do usuário atualizados.")
                else:
                    st.warning("Nenhum usuário encontrado com esse ID.")
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("atualizar o usuário", erro)

    with ui.cartao("exclusao_usuario"):
        st.subheader("Excluir usuário", anchor=False)
        st.caption("Informe o ID da consulta e confira os dados antes de excluir.")
        id_exclusao = ui.campo_id("ID do usuário", "usr_excluir_id", obrigatorio=True)
        if st.button("Ver dados", icon=":material/visibility:", key="usr_ver_excluir"):
            try:
                usuario = usuario_service.buscar(id_exclusao)
                if usuario is None:
                    st.session_state.pop("usuario_para_excluir", None)
                    st.warning("Nenhum usuário encontrado com esse ID.")
                else:
                    st.session_state["usuario_para_excluir"] = usuario.to_dict()
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("carregar o usuário", erro)

        usuario_exclusao = st.session_state.get("usuario_para_excluir", {})
        if usuario_exclusao:
            st.info(
                f"ID {usuario_exclusao['id_usuario']} · {usuario_exclusao['nome']} · "
                f"CPF {usuario_exclusao['cpf'] or '-'} · "
                f"E-mail {usuario_exclusao['email']} · "
                f"Telefone {usuario_exclusao['telefone'] or '-'} · "
                f"Tipo {usuario_exclusao['tipo_usuario']}"
            )
            col_excluir, col_cancelar = st.columns(2)
            with col_excluir:
                excluir = st.button(
                    "Excluir usuário", icon=":material/delete:", key="usr_excluir"
                )
            with col_cancelar:
                cancelar = st.button("Cancelar", key="usr_cancelar_excluir")

            if cancelar:
                st.session_state.pop("usuario_para_excluir", None)
                st.info("Exclusão cancelada. Nenhum dado foi alterado.")
            elif excluir:
                try:
                    id_alvo = usuario_exclusao["id_usuario"]
                    if usuario_service.excluir(id_alvo):
                        st.success(f"Usuário {id_alvo} excluído.")
                        st.session_state.pop("usuario_para_excluir", None)
                        st.session_state.pop("usuario_em_edicao", None)
                    else:
                        st.warning("Nenhum usuário encontrado com esse ID.")
                except ValueError as erro:
                    st.warning(str(erro))
                except Exception as erro:
                    erro_banco("excluir o usuário", erro)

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
            id_novo = executar(
                "vincular o funcionário",
                funcionario_service.criar,
                {
                    "id_usuario": id_usuario_func,
                    "id_posto": id_posto_func,
                    "matricula_servidor": matricula,
                    "cargo": cargo,
                },
            )
            if id_novo:
                st.success(f"Funcionário vinculado com o ID {id_novo}.")

    with ui.cartao("lista_funcionarios"):
        st.subheader("Funcionários vinculados", anchor=False)
        linhas_func = []
        if st.button("Consultar funcionários", key="func_consultar"):
            funcionarios = executar(
                "consultar os funcionários", funcionario_service.listar
            ) or []
            linhas_func = [
                {
                    "ID": f.id_funcionario,
                    "Usuário": f.id_usuario,
                    "Posto": f.id_posto,
                    "Matrícula": f.matricula_servidor,
                    "Cargo": f.cargo,
                }
                for f in funcionarios
            ]
        if linhas_func:
            st.dataframe(linhas_func, hide_index=True, width="stretch")
        else:
            ui.tabela_vazia(
                ["ID", "Usuário", "Posto", "Matrícula", "Cargo"],
                "Nenhum funcionário carregado.",
            )

    with ui.cartao("edicao_funcionario"):
        st.subheader("Editar ou excluir vínculo", anchor=False)
        id_funcionario = ui.campo_id("ID do funcionário", "func_id", True)
        if st.button("Carregar dados", key="func_carregar"):
            funcionario = executar(
                "carregar o funcionário", funcionario_service.buscar, id_funcionario
            )
            if funcionario:
                st.session_state["func_edit_usuario"] = str(funcionario.id_usuario)
                st.session_state["func_edit_posto"] = str(funcionario.id_posto)
                st.session_state["func_edit_matricula"] = funcionario.matricula_servidor
                st.session_state["func_edit_cargo"] = funcionario.cargo
                st.session_state["func_carregado"] = funcionario.id_funcionario

        # Salvar e excluir usam o ID CARREGADO, não o digitado no campo.
        id_func_carregado = st.session_state.get("func_carregado")
        if id_func_carregado:
            st.caption(f"Editando o funcionário de ID {id_func_carregado}.")
        with st.form("form_edicao_funcionario"):
            id_usuario_edicao = ui.campo_id("ID do usuário", "func_edit_usuario", True)
            id_posto_edicao = ui.campo_id("ID do posto", "func_edit_posto", True)
            matricula_edicao = st.text_input(
                "Matrícula do servidor *", key="func_edit_matricula"
            )
            cargo_edicao = st.text_input("Cargo *", key="func_edit_cargo")
            salvar_edicao = st.form_submit_button(
                "Salvar alterações", type="primary", width="stretch",
                key="func_edit_salvar", disabled=not id_func_carregado,
            )

        if salvar_edicao:
            if executar(
                "atualizar o funcionário",
                funcionario_service.atualizar,
                id_func_carregado,
                {
                    "id_usuario": id_usuario_edicao,
                    "id_posto": id_posto_edicao,
                    "matricula_servidor": matricula_edicao,
                    "cargo": cargo_edicao,
                },
            ):
                st.success("Funcionário atualizado.")
        if id_func_carregado and ui.confirmar_exclusao("funcionario", "Excluir vínculo"):
            if executar("excluir o funcionário", funcionario_service.excluir, id_func_carregado):
                st.session_state.pop("func_carregado", None)
                st.success(f"Funcionário {id_func_carregado} excluído.")
