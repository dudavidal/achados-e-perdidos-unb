"""Cadastros auxiliares: categorias, locais e postos de coleta.

Categoria já tem CRUD real (tela → categoria_service → categoria_repository → MySQL).
Locais e postos de coleta continuam apenas visuais.
"""

from pathlib import Path
import sys

from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui
from services import categoria_service
from services.comum import mensagem_erro_banco

TITULO = "Cadastros auxiliares"
DESCRICAO = (
    "Gerencie as categorias de objetos, os locais da universidade e os postos "
    "de coleta usados nos demais formulários."
)

COLUNAS_CATEGORIA = ["ID", "Nome", "Descrição"]
CHAVES_EDICAO_CATEGORIA = ("cat_edit_nome", "cat_edit_descricao")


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
