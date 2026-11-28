"""Cadastros auxiliares: CRUD de categorias, locais e postos de coleta.

Fluxo igual ao de Usuário: tela → service → repository → MySQL.
"""

from pathlib import Path
import sys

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


def executar(acao, funcao, *args):
    """Chama o service e mostra o erro na tela. Devolve None se der erro.

    Erro de preenchimento (ValueError) vira aviso amarelo; erro do banco, vermelho.
    """
    try:
        return funcao(*args)
    except ValueError as erro:
        st.warning(str(erro))
    except Exception as erro:
        st.error(f"Não foi possível {acao}: {mensagem_erro_banco(erro)}")
    return None


def mostrar_tabela(linhas, colunas, mensagem_vazia):
    if linhas:
        st.dataframe(linhas, hide_index=True, width="stretch")
        st.caption(f"{len(linhas)} registro(s) encontrado(s).")
    else:
        ui.tabela_vazia(colunas, mensagem_vazia)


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
            id_novo = executar(
                "cadastrar a categoria",
                categoria_service.criar,
                {"nome_categoria": nome_categoria, "descricao": descricao_categoria},
            )
            if id_novo:
                st.success(f"Categoria cadastrada com o ID {id_novo}.")

    with ui.cartao("lista_categorias"):
        st.subheader("Categorias cadastradas", anchor=False)
        linhas = []
        if st.button("Consultar", icon=":material/search:", key="cat_consultar"):
            categorias = executar("consultar as categorias", categoria_service.listar) or []
            linhas = [
                {"ID": c.id_categoria, "Nome": c.nome_categoria, "Descrição": c.descricao or ""}
                for c in categorias
            ]
        mostrar_tabela(linhas, ["ID", "Nome", "Descrição"], "Nenhuma categoria carregada.")

    with ui.cartao("edicao_categoria"):
        st.subheader("Editar ou excluir categoria", anchor=False)
        id_categoria = ui.campo_id("ID da categoria", "cat_id", True)
        if st.button("Carregar dados", key="cat_carregar"):
            categoria = executar("carregar a categoria", categoria_service.buscar, id_categoria)
            if categoria:
                # Preenche o formulário e guarda o ID carregado.
                st.session_state["cat_edit_nome"] = categoria.nome_categoria
                st.session_state["cat_edit_descricao"] = categoria.descricao or ""
                st.session_state["cat_carregada"] = categoria.id_categoria

        # Salvar e excluir usam o ID CARREGADO, não o digitado no campo.
        id_carregado = st.session_state.get("cat_carregada")
        if id_carregado:
            st.caption(f"Editando a categoria de ID {id_carregado}.")
        with st.form("form_edicao_categoria"):
            nome_edicao = st.text_input("Nome da categoria *", key="cat_edit_nome")
            descricao_edicao = st.text_area("Descrição", key="cat_edit_descricao")
            salvar = st.form_submit_button(
                "Salvar alterações", type="primary", width="stretch",
                key="cat_edit_salvar", disabled=not id_carregado,
            )
        if salvar:
            if executar(
                "atualizar a categoria",
                categoria_service.atualizar,
                id_carregado,
                {"nome_categoria": nome_edicao, "descricao": descricao_edicao},
            ):
                st.success("Categoria atualizada.")
        if id_carregado and ui.confirmar_exclusao("categoria", "Excluir categoria"):
            if executar("excluir a categoria", categoria_service.excluir, id_carregado):
                st.session_state.pop("cat_carregada", None)
                st.success(f"Categoria {id_carregado} excluída.")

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
            id_novo = executar(
                "cadastrar o local",
                local_service.criar,
                {
                    "campus": campus,
                    "bloco_predio": bloco_predio,
                    "ponto_referencia": ponto_referencia,
                },
            )
            if id_novo:
                st.success(f"Local cadastrado com o ID {id_novo}.")

    with ui.cartao("lista_locais"):
        st.subheader("Locais cadastrados", anchor=False)
        linhas = []
        if st.button("Consultar", icon=":material/search:", key="local_consultar"):
            locais = executar("consultar os locais", local_service.listar) or []
            linhas = [
                {
                    "ID": l.id_local,
                    "Campus": l.campus,
                    "Bloco ou prédio": l.bloco_predio,
                    "Ponto de referência": l.ponto_referencia or "",
                }
                for l in locais
            ]
        mostrar_tabela(
            linhas,
            ["ID", "Campus", "Bloco ou prédio", "Ponto de referência"],
            "Nenhum local carregado.",
        )

    with ui.cartao("edicao_local"):
        st.subheader("Editar ou excluir local", anchor=False)
        id_local = ui.campo_id("ID do local", "local_id", True)
        if st.button("Carregar dados", key="local_carregar"):
            local = executar("carregar o local", local_service.buscar, id_local)
            if local:
                st.session_state["local_edit_campus"] = local.campus
                st.session_state["local_edit_bloco"] = local.bloco_predio
                st.session_state["local_edit_referencia"] = local.ponto_referencia or ""
                st.session_state["local_carregado"] = local.id_local

        id_carregado = st.session_state.get("local_carregado")
        if id_carregado:
            st.caption(f"Editando o local de ID {id_carregado}.")
        with st.form("form_edicao_local"):
            campus_edicao = st.text_input("Campus *", key="local_edit_campus")
            bloco_edicao = st.text_input("Bloco ou prédio *", key="local_edit_bloco")
            referencia_edicao = st.text_input(
                "Ponto de referência", key="local_edit_referencia"
            )
            salvar = st.form_submit_button(
                "Salvar alterações", type="primary", width="stretch",
                key="local_edit_salvar", disabled=not id_carregado,
            )
        if salvar:
            if executar(
                "atualizar o local",
                local_service.atualizar,
                id_carregado,
                {
                    "campus": campus_edicao,
                    "bloco_predio": bloco_edicao,
                    "ponto_referencia": referencia_edicao,
                },
            ):
                st.success("Local atualizado.")
        if id_carregado and ui.confirmar_exclusao("local", "Excluir local"):
            if executar("excluir o local", local_service.excluir, id_carregado):
                st.session_state.pop("local_carregado", None)
                st.success(f"Local {id_carregado} excluído.")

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
            id_novo = executar(
                "cadastrar o posto de coleta",
                posto_coleta_service.criar,
                {
                    "nome_posto": nome_posto,
                    "id_local": id_local_posto,
                    "horario_funcionamento": horario,
                    "telefone": telefone,
                },
            )
            if id_novo:
                st.success(f"Posto de coleta cadastrado com o ID {id_novo}.")

    with ui.cartao("lista_postos"):
        st.subheader("Postos de coleta cadastrados", anchor=False)
        campus_filtro = st.text_input("Filtrar por campus", key="posto_filtro_campus")
        linhas = []
        if st.button("Consultar", icon=":material/search:", key="posto_consultar"):
            postos = executar(
                "consultar os postos", posto_coleta_service.listar, campus_filtro
            ) or []
            linhas = [
                {
                    "ID": p.id_posto,
                    "Nome": p.nome_posto,
                    "Local": p.id_local,
                    "Horário": p.horario_funcionamento or "",
                    "Telefone": p.telefone or "",
                }
                for p in postos
            ]
        mostrar_tabela(
            linhas,
            ["ID", "Nome", "Local", "Horário", "Telefone"],
            "Nenhum posto de coleta carregado.",
        )

    with ui.cartao("edicao_posto"):
        st.subheader("Editar ou excluir posto de coleta", anchor=False)
        id_posto = ui.campo_id("ID do posto", "posto_id", True)
        if st.button("Carregar dados", key="posto_carregar"):
            posto = executar("carregar o posto", posto_coleta_service.buscar, id_posto)
            if posto:
                st.session_state["posto_edit_nome"] = posto.nome_posto
                st.session_state["posto_edit_local"] = str(posto.id_local)
                st.session_state["posto_edit_horario"] = posto.horario_funcionamento or ""
                st.session_state["posto_edit_telefone"] = posto.telefone or ""
                st.session_state["posto_carregado"] = posto.id_posto

        id_carregado = st.session_state.get("posto_carregado")
        if id_carregado:
            st.caption(f"Editando o posto de coleta de ID {id_carregado}.")
        with st.form("form_edicao_posto"):
            nome_edicao = st.text_input("Nome do posto *", key="posto_edit_nome")
            id_local_edicao = ui.campo_id("ID do local", "posto_edit_local", True)
            horario_edicao = st.text_input(
                "Horário de funcionamento", key="posto_edit_horario"
            )
            telefone_edicao = st.text_input("Telefone", key="posto_edit_telefone")
            salvar = st.form_submit_button(
                "Salvar alterações", type="primary", width="stretch",
                key="posto_edit_salvar", disabled=not id_carregado,
            )
        if salvar:
            if executar(
                "atualizar o posto",
                posto_coleta_service.atualizar,
                id_carregado,
                {
                    "nome_posto": nome_edicao,
                    "id_local": id_local_edicao,
                    "horario_funcionamento": horario_edicao,
                    "telefone": telefone_edicao,
                },
            ):
                st.success("Posto de coleta atualizado.")
        if id_carregado and ui.confirmar_exclusao("posto", "Excluir posto"):
            if executar("excluir o posto", posto_coleta_service.excluir, id_carregado):
                st.session_state.pop("posto_carregado", None)
                st.success(f"Posto de coleta {id_carregado} excluído.")
