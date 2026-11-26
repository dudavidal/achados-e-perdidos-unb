"""Consulta pública de objetos e gestão dos registros pelos usuários."""

from pathlib import Path
import sys

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import sessao
import ui
from repositories import memoria

TITULO = "Objetos"
DESCRICAO = "Consulte os objetos registrados e, quando autenticado, edite os dados e envie fotos."

ui.configurar(TITULO, DESCRICAO, ":material/inventory_2:")
ui.navegacao()
ui.cabecalho(TITULO, DESCRICAO)

categorias = memoria.listar_categorias()
opcoes_categoria = {
    c["nome_categoria"]: c["id_categoria"] for c in categorias
}

with ui.card("filtros_objetos"):
    st.subheader("Filtrar objetos", anchor=False)
    col_termo, col_categoria, col_status = st.columns(3)
    with col_termo:
        termo = st.text_input("Buscar por título", key="filtro_termo_objeto")
    with col_categoria:
        categoria = st.selectbox(
            "Categoria",
            ["Todas"] + list(opcoes_categoria),
            key="filtro_categoria_objeto",
        )
    with col_status:
        status = st.selectbox(
            "Status",
            ["Todos", "Registrado", "Encontrado", "Ativo", "Em devolução", "Devolvido"],
            key="filtro_status_objeto",
        )

filtros = {
    "termo": termo,
    "id_categoria": opcoes_categoria.get(categoria),
    "status": None if status == "Todos" else status,
}
objetos = memoria.listar_objetos(filtros)

with ui.card("lista_objetos"):
    st.subheader(f"Resultados ({len(objetos)})", anchor=False)
    if objetos:
        st.dataframe(
            [
                {
                    "ID": o["id_objeto"],
                    "Título": o["titulo"],
                    "Categoria": o["categoria"],
                    "Marca": o["marca"] or "—",
                    "Cor": o["cor"] or "—",
                    "Status": o["status"],
                    "Cadastro": o["data_cadastro"],
                    "Fotos": memoria.contar_anexos_objeto(o["id_objeto"]),
                }
                for o in objetos
            ],
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("Nenhum objeto encontrado com os filtros atuais.")


if not sessao.logado():
    with ui.card("acesso_gestao"):
        st.info("Entre na sua conta para cadastrar, editar ou excluir objetos e enviar fotos.")
        st.page_link(
            "pages/00_Login_Cadastro.py",
            label="Entrar ou criar conta",
            icon=":material/login:",
            width="stretch",
        )
    st.stop()

col_criar, col_editar = st.columns(2)

with col_criar:
    with ui.card("criar_objeto"):
        st.subheader("Cadastrar objeto", anchor=False)
        with st.form("form_criar_objeto"):
            titulo_novo = st.text_input("Título *", key="obj_titulo_novo")
            categoria_nova = st.selectbox(
                "Categoria *", list(opcoes_categoria), key="obj_categoria_novo"
            )
            descricao_nova = st.text_area("Descrição", key="obj_descricao_novo")
            col_marca, col_cor = st.columns(2)
            with col_marca:
                marca_nova = st.text_input("Marca", key="obj_marca_novo")
            with col_cor:
                cor_nova = st.text_input("Cor", key="obj_cor_novo")
            criar = st.form_submit_button("Cadastrar", key="obj_criar")

        if criar:
            try:
                objeto = memoria.criar_objeto(
                    {
                        "id_categoria": opcoes_categoria[categoria_nova],
                        "titulo": titulo_novo,
                        "descricao": descricao_nova,
                        "marca": marca_nova,
                        "cor": cor_nova,
                        "status": "Registrado",
                    }
                )
                st.success(f"Objeto #{objeto['id_objeto']} cadastrado.")
                st.rerun()
            except ValueError as erro:
                st.error(str(erro))

with col_editar:
    with ui.card("editar_objeto"):
        st.subheader("Editar objeto", anchor=False)
        objetos_todos = memoria.listar_objetos()
        opcoes_objeto = {
            f"#{o['id_objeto']} — {o['titulo']}": o for o in objetos_todos
        }

        if not opcoes_objeto:
            st.info("Cadastre um objeto antes de editar.")
        else:
            def carregar_objeto() -> None:
                selecionado = opcoes_objeto.get(st.session_state.get("obj_editar_alvo"))
                if not selecionado:
                    return
                st.session_state["obj_editar_titulo"] = selecionado["titulo"]
                st.session_state["obj_editar_descricao"] = selecionado["descricao"] or ""
                st.session_state["obj_editar_marca"] = selecionado["marca"] or ""
                st.session_state["obj_editar_cor"] = selecionado["cor"] or ""
                indice = next(
                    (
                        i
                        for i, cat in enumerate(categorias)
                        if cat["id_categoria"] == selecionado["id_categoria"]
                    ),
                    0,
                )
                st.session_state["obj_editar_categoria"] = list(opcoes_categoria)[indice]
                st.session_state["obj_editar_status"] = selecionado["status"]

            alvo = st.selectbox(
                "Objeto", list(opcoes_objeto), key="obj_editar_alvo",
                on_change=carregar_objeto,
            )
            atual = opcoes_objeto[alvo]
            with st.form("form_editar_objeto"):
                titulo_edit = st.text_input(
                    "Título *",
                    value=atual["titulo"],
                    key="obj_editar_titulo",
                )
                categorias_lista = list(opcoes_categoria)
                indice_atual = next(
                    (
                        i
                        for i, cat in enumerate(categorias)
                        if cat["id_categoria"] == atual["id_categoria"]
                    ),
                    0,
                )
                categoria_edit = st.selectbox(
                    "Categoria",
                    categorias_lista,
                    index=indice_atual,
                    key="obj_editar_categoria",
                )
                descricao_edit = st.text_area(
                    "Descrição", value=atual["descricao"] or "", key="obj_editar_descricao"
                )
                col_marca_e, col_cor_e = st.columns(2)
                with col_marca_e:
                    marca_edit = st.text_input(
                        "Marca", value=atual["marca"] or "", key="obj_editar_marca"
                    )
                with col_cor_e:
                    cor_edit = st.text_input(
                        "Cor", value=atual["cor"] or "", key="obj_editar_cor"
                    )
                status_edit = st.selectbox(
                    "Status",
                    ["Registrado", "Encontrado", "Ativo", "Em devolução", "Devolvido"],
                    key="obj_editar_status",
                )
                salvar = st.form_submit_button("Salvar alterações", key="obj_salvar")

            if salvar:
                try:
                    memoria.atualizar_objeto(
                        atual["id_objeto"],
                        {
                            "id_categoria": opcoes_categoria[categoria_edit],
                            "titulo": titulo_edit,
                            "descricao": descricao_edit,
                            "marca": marca_edit,
                            "cor": cor_edit,
                            "status": status_edit,
                        },
                    )
                    st.success("Objeto atualizado.")
                    st.rerun()
                except ValueError as erro:
                    st.error(str(erro))

            if memoria.pode_excluir_objeto(atual["id_objeto"]):
                if st.button(
                    "Excluir objeto",
                    icon=":material/delete:",
                    key="obj_excluir",
                ):
                    memoria.excluir_objeto(atual["id_objeto"])
                    st.success("Objeto excluído.")
                    st.rerun()
            else:
                st.caption(
                    "Exclusão indisponível: há registro ou anexo vinculado "
                    "(ON DELETE RESTRICT)."
                )


with ui.card("fotos_objeto"):
    st.subheader("Fotos do objeto", anchor=False)
    st.caption(
        "Os arquivos são enviados como binário para a coluna `arquivo` (LONGBLOB)."
    )
    if not opcoes_objeto:
        st.info("Cadastre um objeto antes de enviar fotos.")
    else:
        alvo_foto = st.selectbox(
            "Objeto", list(opcoes_objeto), key="obj_foto_alvo"
        )
        id_foto = opcoes_objeto[alvo_foto]["id_objeto"]
        anexos = memoria.listar_anexos_objeto(id_foto)
        if anexos:
            st.dataframe(
                [
                    {
                        "ID": a["id_anexo"],
                        "Arquivo": a["nome_arquivo"],
                        "Tipo": a["tipo_arquivo"],
                    }
                    for a in anexos
                ],
                hide_index=True,
                width="stretch",
            )
        else:
            st.caption("Nenhuma foto enviada para este objeto.")

        with st.form("form_foto_objeto"):
            arquivo = st.file_uploader(
                "Selecione uma imagem",
                type=["png", "jpg", "jpeg", "webp"],
                key="obj_foto_upload",
            )
            enviar = st.form_submit_button("Enviar foto", key="obj_foto_enviar")

        if enviar:
            if arquivo is None:
                st.warning("Selecione um arquivo.")
            else:
                try:
                    memoria.anexar_objeto(
                        id_foto,
                        bytes(arquivo.getbuffer()),
                        arquivo.name,
                        arquivo.type or "application/octet-stream",
                    )
                    st.success("Foto enviada.")
                    st.rerun()
                except ValueError as erro:
                    st.error(str(erro))
