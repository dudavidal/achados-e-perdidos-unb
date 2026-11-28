"""Cadastros auxiliares: categorias, locais e postos de coleta.

As três abas têm CRUD real: tela → service → repository → MySQL.
"""

from pathlib import Path
import sys

from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui
from services import categoria_service, local_service, posto_coleta_service
from services.comum import mensagem_erro_banco

TITULO = "Cadastros auxiliares"
DESCRICAO = (
    "Gerencie as categorias de objetos, os locais da universidade e os postos "
    "de coleta usados nos demais formulários."
)

COLUNAS_CATEGORIA = ["ID", "Nome", "Descrição"]
CHAVES_EDICAO_CATEGORIA = ("cat_edit_nome", "cat_edit_descricao")

COLUNAS_LOCAL = ["ID", "Campus", "Bloco ou prédio", "Ponto de referência"]
CHAVES_CADASTRO_LOCAL = ("local_campus", "local_bloco", "local_referencia")
CHAVES_EDICAO_LOCAL = ("local_edit_campus", "local_edit_bloco", "local_edit_referencia")

COLUNAS_POSTO = ["ID", "Nome", "Local", "Horário", "Telefone"]
CHAVES_CADASTRO_POSTO = ("posto_nome", "posto_id_local", "posto_horario", "posto_telefone")
CHAVES_EDICAO_POSTO = (
    "posto_edit_nome",
    "posto_edit_local",
    "posto_edit_horario",
    "posto_edit_telefone",
)


def erro_banco(acao: str, erro: Exception) -> None:
    st.error(f"Não foi possível {acao}: {mensagem_erro_banco(erro)}")


def avisar_depois(chave: str, mensagem: str | None) -> None:
    """Guarda uma mensagem de sucesso e recarrega a página.

    O recarregamento faz a lista (que fica acima dos formulários) já aparecer
    atualizada; a mensagem é mostrada no cartão certo depois do recarregamento.
    Chamar FORA do try/except: o st.rerun() funciona lançando uma exceção interna.
    """
    if not mensagem:
        return
    st.session_state[f"aviso_{chave}"] = mensagem
    st.rerun()


def mostrar_aviso(chave: str) -> None:
    mensagem = st.session_state.pop(f"aviso_{chave}", None)
    if mensagem:
        st.success(mensagem)


def linhas_categoria(categorias: list[Any]) -> list[dict[str, Any]]:
    """Formata objetos Categoria para a tabela."""
    return [
        {
            "ID": categoria.id_categoria,
            "Nome": categoria.nome_categoria,
            "Descrição": categoria.descricao or "",
        }
        for categoria in categorias
    ]


def linhas_local(locais: list[Any]) -> list[dict[str, Any]]:
    """Formata objetos Local para a tabela."""
    return [
        {
            "ID": local.id_local,
            "Campus": local.campus,
            "Bloco ou prédio": local.bloco_predio,
            "Ponto de referência": local.ponto_referencia or "",
        }
        for local in locais
    ]


def linhas_posto(postos: list[Any]) -> list[dict[str, Any]]:
    """Formata objetos PostoColeta para a tabela."""
    return [
        {
            "ID": posto.id_posto,
            "Nome": posto.nome_posto,
            "Local": posto.local_descricao,
            "Horário": posto.horario_funcionamento or "",
            "Telefone": posto.telefone or "",
        }
        for posto in postos
    ]


ui.cabecalho(TITULO, DESCRICAO)

aba_categorias, aba_locais, aba_postos = st.tabs(
    ["Categorias", "Locais", "Postos de coleta"]
)

with aba_categorias:
    # Depois de cadastrar/excluir, limpa o formulário de edição antes dos campos serem
    # desenhados (o Streamlit não deixa mudar um campo que já está na tela).
    if st.session_state.pop("cat_limpar_cadastro", False):
        for chave in ("cat_nome", "cat_descricao"):
            st.session_state.pop(chave, None)
    if st.session_state.pop("cat_limpar_edicao", False):
        for chave in CHAVES_EDICAO_CATEGORIA + ("cat_id", "conf_categoria"):
            st.session_state.pop(chave, None)
        st.session_state.pop("categoria_em_edicao", None)

    with ui.cartao("cadastro_categoria"):
        st.subheader("Cadastrar categoria", anchor=False)
        with st.form("form_cadastro_categoria"):
            nome_categoria = st.text_input("Nome da categoria *", key="cat_nome")
            descricao_categoria = st.text_area("Descrição", key="cat_descricao")
            cadastrar = st.form_submit_button(
                "Cadastrar", type="primary", width="stretch", key="cat_salvar"
            )
        if cadastrar:
            sucesso = None
            try:
                id_novo = categoria_service.criar(
                    {
                        "nome_categoria": nome_categoria,
                        "descricao": descricao_categoria,
                    }
                )
                sucesso = f"Categoria cadastrada com o ID {id_novo}."
                st.session_state["cat_limpar_cadastro"] = True
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("cadastrar a categoria", erro)
            avisar_depois("cadastro_categoria", sucesso)
        mostrar_aviso("cadastro_categoria")

    with ui.cartao("lista_categorias"):
        st.subheader("Categorias cadastradas", anchor=False)
        filtro_nome = st.text_input("Filtrar por nome", key="cat_filtro_nome")
        if st.button("Consultar", icon=":material/search:", key="cat_consultar"):
            # A partir do primeiro clique a lista fica visível e é recarregada
            # sozinha sempre que a página atualizar (ex.: depois de um cadastro).
            st.session_state["cat_listar"] = True

        linhas: list[dict[str, Any]] = []
        if st.session_state.get("cat_listar"):
            try:
                linhas = linhas_categoria(
                    categoria_service.listar({"nome_categoria": filtro_nome})
                )
            except Exception as erro:
                erro_banco("consultar as categorias", erro)

        if linhas:
            st.dataframe(linhas, hide_index=True, width="stretch")
            st.caption(f"{len(linhas)} categoria(s) encontrada(s).")
        else:
            ui.tabela_vazia(COLUNAS_CATEGORIA, "Nenhuma categoria encontrada.")

    with ui.cartao("edicao_categoria"):
        st.subheader("Editar ou excluir categoria", anchor=False)
        id_categoria = ui.campo_id("ID da categoria", "cat_id", True)
        if st.button("Carregar dados", key="cat_carregar"):
            try:
                categoria = categoria_service.buscar(id_categoria)
                if categoria is None:
                    st.session_state.pop("categoria_em_edicao", None)
                    st.warning("Nenhuma categoria encontrada com esse ID.")
                else:
                    # Preenche os campos do formulário com o que veio do banco.
                    st.session_state["categoria_em_edicao"] = categoria.id_categoria
                    st.session_state["cat_edit_nome"] = categoria.nome_categoria
                    st.session_state["cat_edit_descricao"] = categoria.descricao or ""
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("carregar a categoria", erro)

        # Salvar e excluir usam o ID que foi CARREGADO, não o que está digitado
        # no campo. Assim, trocar o número depois de carregar não altera outra linha.
        id_em_edicao = st.session_state.get("categoria_em_edicao")
        if id_em_edicao:
            st.caption(f"Editando a categoria de ID {id_em_edicao}.")
        else:
            st.caption("Informe o ID e clique em Carregar dados para editar ou excluir.")

        with st.form("form_edicao_categoria"):
            nome_edicao = st.text_input("Nome da categoria *", key="cat_edit_nome")
            descricao_edicao = st.text_area("Descrição", key="cat_edit_descricao")
            salvar = st.form_submit_button(
                "Salvar alterações",
                type="primary",
                width="stretch",
                key="cat_edit_salvar",
                disabled=not id_em_edicao,
            )
        if salvar:
            sucesso = None
            try:
                atualizado = categoria_service.atualizar(
                    id_em_edicao,
                    {"nome_categoria": nome_edicao, "descricao": descricao_edicao},
                )
                if atualizado:
                    sucesso = f"Categoria {id_em_edicao} atualizada."
                else:
                    st.warning("Essa categoria não existe mais no banco.")
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("atualizar a categoria", erro)
            avisar_depois("edicao_categoria", sucesso)

        if id_em_edicao and ui.confirmar_exclusao("categoria", "Excluir categoria"):
            sucesso = None
            try:
                if categoria_service.excluir(id_em_edicao):
                    sucesso = f"Categoria {id_em_edicao} excluída."
                    st.session_state["cat_limpar_edicao"] = True
                else:
                    st.warning("Essa categoria não existe mais no banco.")
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("excluir a categoria", erro)
            avisar_depois("edicao_categoria", sucesso)
        mostrar_aviso("edicao_categoria")

with aba_locais:
    # Mesmo esquema da aba Categorias: limpa os campos antes de desenhá-los.
    if st.session_state.pop("local_limpar_cadastro", False):
        for chave in CHAVES_CADASTRO_LOCAL:
            st.session_state.pop(chave, None)
    if st.session_state.pop("local_limpar_edicao", False):
        for chave in CHAVES_EDICAO_LOCAL + ("local_id", "conf_local"):
            st.session_state.pop(chave, None)
        st.session_state.pop("local_em_edicao", None)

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
            sucesso = None
            try:
                id_novo = local_service.criar(
                    {
                        "campus": campus,
                        "bloco_predio": bloco_predio,
                        "ponto_referencia": ponto_referencia,
                    }
                )
                sucesso = f"Local cadastrado com o ID {id_novo}."
                st.session_state["local_limpar_cadastro"] = True
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("cadastrar o local", erro)
            avisar_depois("cadastro_local", sucesso)
        mostrar_aviso("cadastro_local")

    with ui.cartao("lista_locais"):
        st.subheader("Locais cadastrados", anchor=False)
        col_campus, col_bloco = st.columns(2)
        with col_campus:
            filtro_campus = st.text_input("Filtrar por campus", key="local_filtro_campus")
        with col_bloco:
            filtro_bloco = st.text_input(
                "Filtrar por bloco ou prédio", key="local_filtro_bloco"
            )
        if st.button("Consultar", icon=":material/search:", key="local_consultar"):
            st.session_state["local_listar"] = True

        linhas_loc: list[dict[str, Any]] = []
        if st.session_state.get("local_listar"):
            try:
                linhas_loc = linhas_local(
                    local_service.listar(
                        {"campus": filtro_campus, "bloco_predio": filtro_bloco}
                    )
                )
            except Exception as erro:
                erro_banco("consultar os locais", erro)

        if linhas_loc:
            st.dataframe(linhas_loc, hide_index=True, width="stretch")
            st.caption(f"{len(linhas_loc)} local(is) encontrado(s).")
        else:
            ui.tabela_vazia(COLUNAS_LOCAL, "Nenhum local encontrado.")

    with ui.cartao("edicao_local"):
        st.subheader("Editar ou excluir local", anchor=False)
        id_local = ui.campo_id("ID do local", "local_id", True)
        if st.button("Carregar dados", key="local_carregar"):
            try:
                local = local_service.buscar(id_local)
                if local is None:
                    st.session_state.pop("local_em_edicao", None)
                    st.warning("Nenhum local encontrado com esse ID.")
                else:
                    st.session_state["local_em_edicao"] = local.id_local
                    st.session_state["local_edit_campus"] = local.campus
                    st.session_state["local_edit_bloco"] = local.bloco_predio
                    st.session_state["local_edit_referencia"] = local.ponto_referencia or ""
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("carregar o local", erro)

        # Salvar e excluir usam o ID CARREGADO, não o digitado no campo.
        id_local_carregado = st.session_state.get("local_em_edicao")
        if id_local_carregado:
            st.caption(f"Editando o local de ID {id_local_carregado}.")
        else:
            st.caption("Informe o ID e clique em Carregar dados para editar ou excluir.")

        with st.form("form_edicao_local"):
            campus_edicao = st.text_input("Campus *", key="local_edit_campus")
            bloco_edicao = st.text_input("Bloco ou prédio *", key="local_edit_bloco")
            referencia_edicao = st.text_input(
                "Ponto de referência", key="local_edit_referencia"
            )
            salvar = st.form_submit_button(
                "Salvar alterações",
                type="primary",
                width="stretch",
                key="local_edit_salvar",
                disabled=not id_local_carregado,
            )
        if salvar:
            sucesso = None
            try:
                atualizado = local_service.atualizar(
                    id_local_carregado,
                    {
                        "campus": campus_edicao,
                        "bloco_predio": bloco_edicao,
                        "ponto_referencia": referencia_edicao,
                    },
                )
                if atualizado:
                    sucesso = f"Local {id_local_carregado} atualizado."
                else:
                    st.warning("Esse local não existe mais no banco.")
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("atualizar o local", erro)
            avisar_depois("edicao_local", sucesso)

        if id_local_carregado and ui.confirmar_exclusao("local", "Excluir local"):
            sucesso = None
            try:
                if local_service.excluir(id_local_carregado):
                    sucesso = f"Local {id_local_carregado} excluído."
                    st.session_state["local_limpar_edicao"] = True
                else:
                    st.warning("Esse local não existe mais no banco.")
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("excluir o local", erro)
            avisar_depois("edicao_local", sucesso)
        mostrar_aviso("edicao_local")

with aba_postos:
    if st.session_state.pop("posto_limpar_cadastro", False):
        for chave in CHAVES_CADASTRO_POSTO:
            st.session_state.pop(chave, None)
    if st.session_state.pop("posto_limpar_edicao", False):
        for chave in CHAVES_EDICAO_POSTO + ("posto_id", "conf_posto"):
            st.session_state.pop(chave, None)
        st.session_state.pop("posto_em_edicao", None)

    with ui.cartao("cadastro_posto"):
        st.subheader("Cadastrar posto de coleta", anchor=False)
        with st.form("form_cadastro_posto"):
            nome_posto = st.text_input("Nome do posto *", key="posto_nome")
            id_local_posto = ui.campo_id("ID do local", "posto_id_local", True)
            horario = st.text_input("Horário de funcionamento", key="posto_horario")
            telefone = st.text_input("Telefone", key="posto_telefone")
            cadastrar = st.form_submit_button(
                "Cadastrar",
                type="primary",
                width="stretch",
                key="posto_salvar",
            )
        if cadastrar:
            sucesso = None
            try:
                id_novo = posto_coleta_service.criar(
                    {
                        "nome_posto": nome_posto,
                        "id_local": id_local_posto,
                        "horario_funcionamento": horario,
                        "telefone": telefone,
                    }
                )
                sucesso = f"Posto de coleta cadastrado com o ID {id_novo}."
                st.session_state["posto_limpar_cadastro"] = True
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("cadastrar o posto de coleta", erro)
            avisar_depois("cadastro_posto", sucesso)
        mostrar_aviso("cadastro_posto")

    with ui.cartao("lista_postos"):
        st.subheader("Postos de coleta cadastrados", anchor=False)
        col_campus, col_nome = st.columns(2)
        with col_campus:
            campus_filtro = st.text_input("Filtrar por campus", key="posto_filtro_campus")
        with col_nome:
            nome_filtro = st.text_input("Filtrar por nome", key="posto_filtro_nome")
        if st.button("Consultar", icon=":material/search:", key="posto_consultar"):
            st.session_state["posto_listar"] = True

        linhas_pst: list[dict[str, Any]] = []
        if st.session_state.get("posto_listar"):
            try:
                linhas_pst = linhas_posto(
                    posto_coleta_service.listar(
                        {"campus": campus_filtro, "nome_posto": nome_filtro}
                    )
                )
            except Exception as erro:
                erro_banco("consultar os postos de coleta", erro)

        if linhas_pst:
            st.dataframe(linhas_pst, hide_index=True, width="stretch")
            st.caption(f"{len(linhas_pst)} posto(s) encontrado(s).")
        else:
            ui.tabela_vazia(COLUNAS_POSTO, "Nenhum posto de coleta encontrado.")

    with ui.cartao("edicao_posto"):
        st.subheader("Editar ou excluir posto de coleta", anchor=False)
        id_posto = ui.campo_id("ID do posto", "posto_id", True)
        if st.button("Carregar dados", key="posto_carregar"):
            try:
                posto = posto_coleta_service.buscar(id_posto)
                if posto is None:
                    st.session_state.pop("posto_em_edicao", None)
                    st.warning("Nenhum posto de coleta encontrado com esse ID.")
                else:
                    st.session_state["posto_em_edicao"] = posto.id_posto
                    st.session_state["posto_edit_nome"] = posto.nome_posto
                    st.session_state["posto_edit_local"] = str(posto.id_local)
                    st.session_state["posto_edit_horario"] = (
                        posto.horario_funcionamento or ""
                    )
                    st.session_state["posto_edit_telefone"] = posto.telefone or ""
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("carregar o posto de coleta", erro)

        # Salvar e excluir usam o ID CARREGADO, não o digitado no campo.
        id_posto_carregado = st.session_state.get("posto_em_edicao")
        if id_posto_carregado:
            st.caption(f"Editando o posto de coleta de ID {id_posto_carregado}.")
        else:
            st.caption("Informe o ID e clique em Carregar dados para editar ou excluir.")

        with st.form("form_edicao_posto"):
            nome_edicao = st.text_input("Nome do posto *", key="posto_edit_nome")
            id_local_edicao = ui.campo_id("ID do local", "posto_edit_local", True)
            horario_edicao = st.text_input(
                "Horário de funcionamento", key="posto_edit_horario"
            )
            telefone_edicao = st.text_input("Telefone", key="posto_edit_telefone")
            salvar = st.form_submit_button(
                "Salvar alterações",
                type="primary",
                width="stretch",
                key="posto_edit_salvar",
                disabled=not id_posto_carregado,
            )
        if salvar:
            sucesso = None
            try:
                atualizado = posto_coleta_service.atualizar(
                    id_posto_carregado,
                    {
                        "nome_posto": nome_edicao,
                        "id_local": id_local_edicao,
                        "horario_funcionamento": horario_edicao,
                        "telefone": telefone_edicao,
                    },
                )
                if atualizado:
                    sucesso = f"Posto de coleta {id_posto_carregado} atualizado."
                else:
                    st.warning("Esse posto de coleta não existe mais no banco.")
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("atualizar o posto de coleta", erro)
            avisar_depois("edicao_posto", sucesso)

        if id_posto_carregado and ui.confirmar_exclusao("posto", "Excluir posto"):
            sucesso = None
            try:
                if posto_coleta_service.excluir(id_posto_carregado):
                    sucesso = f"Posto de coleta {id_posto_carregado} excluído."
                    st.session_state["posto_limpar_edicao"] = True
                else:
                    st.warning("Esse posto de coleta não existe mais no banco.")
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                erro_banco("excluir o posto de coleta", erro)
            avisar_depois("edicao_posto", sucesso)
        mostrar_aviso("edicao_posto")
