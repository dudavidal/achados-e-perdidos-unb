"""Telas de objetos: consulta, cadastro, edição, exclusão e fotos.

Fluxo igual ao de Usuário: tela → objeto_service → repositórios → MySQL.
"""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui
from services import anexo_service, objeto_service
from services.comum import mensagem_erro_banco

TITULO = "Objetos"
DESCRICAO = "Consulte, cadastre, edite e exclua objetos e envie fotos."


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
        consultar = st.button("Consultar", icon=":material/search:", key="obj_consultar")

    with ui.cartao("lista_objetos"):
        st.subheader("Resultados", anchor=False)
        linhas = []
        if consultar:
            objetos = executar(
                "consultar os objetos",
                objeto_service.listar,
                {
                    "titulo": termo,
                    "id_categoria": id_categoria,
                    "status": "" if status == "Todos" else status,
                },
            ) or []
            linhas = [
                {
                    "ID": o.id_objeto,
                    "Título": o.titulo,
                    "Categoria": o.id_categoria,
                    "Marca": o.marca or "",
                    "Cor": o.cor or "",
                    "Status": o.status,
                    "Cadastro": o.data_cadastro,
                }
                for o in objetos
            ]
        if linhas:
            st.dataframe(linhas, hide_index=True, width="stretch")
        else:
            ui.tabela_vazia(
                ["ID", "Título", "Categoria", "Marca", "Cor", "Status", "Cadastro"],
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
            id_novo = executar(
                "cadastrar o objeto",
                objeto_service.criar,
                {
                    "titulo": titulo,
                    "id_categoria": id_categoria_novo,
                    "descricao": descricao,
                    "marca": marca,
                    "cor": cor,
                    "status": status_novo,
                },
            )
            if id_novo:
                st.success(f"Objeto cadastrado com o ID {id_novo}.")

with aba_editar:
    with ui.cartao("edicao_objeto"):
        st.subheader("Editar ou excluir objeto", anchor=False)
        id_objeto = ui.campo_id("ID do objeto", "obj_id", True)
        if st.button("Carregar dados", key="obj_carregar"):
            objeto = executar("carregar o objeto", objeto_service.buscar, id_objeto)
            if objeto:
                st.session_state["obj_edit_titulo"] = objeto.titulo
                st.session_state["obj_edit_categoria"] = str(objeto.id_categoria)
                st.session_state["obj_edit_descricao"] = objeto.descricao or ""
                st.session_state["obj_edit_marca"] = objeto.marca or ""
                st.session_state["obj_edit_cor"] = objeto.cor or ""
                if objeto.status in ui.STATUS_OBJETO:
                    st.session_state["obj_edit_status"] = objeto.status
                st.session_state["obj_carregado"] = objeto.id_objeto

        # Salvar e excluir usam o ID CARREGADO, não o digitado no campo.
        id_carregado = st.session_state.get("obj_carregado")
        if id_carregado:
            st.caption(f"Editando o objeto de ID {id_carregado}.")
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
                "Salvar alterações", type="primary", width="stretch",
                key="obj_edit_salvar", disabled=not id_carregado,
            )

        if salvar:
            if executar(
                "atualizar o objeto",
                objeto_service.atualizar,
                id_carregado,
                {
                    "titulo": titulo_edicao,
                    "id_categoria": id_categoria_edicao,
                    "descricao": descricao_edicao,
                    "marca": marca_edicao,
                    "cor": cor_edicao,
                    "status": status_edicao,
                },
            ):
                st.success("Objeto atualizado.")
        st.caption(
            "A exclusão pode ser restrita pelo banco quando existirem registros "
            "ou anexos vinculados ao objeto."
        )
        if id_carregado and ui.confirmar_exclusao("objeto", "Excluir objeto"):
            if executar("excluir o objeto", objeto_service.excluir, id_carregado):
                st.session_state.pop("obj_carregado", None)
                st.success(f"Objeto {id_carregado} excluído.")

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
        else:
            st.caption("Nenhum arquivo selecionado.")

        if st.button("Enviar foto", icon=":material/upload:", key="obj_foto_enviar"):
            # A imagem é gravada como dado binário (LONGBLOB) na tabela Anexo.
            id_anexo = executar(
                "enviar a foto", objeto_service.enviar_foto, id_objeto_foto, arquivo
            )
            if id_anexo:
                st.success(f"Foto salva no banco com o ID {id_anexo}.")

        st.subheader("Fotos cadastradas", anchor=False)
        fotos = []
        if str(id_objeto_foto or "").strip():
            fotos = executar(
                "consultar as fotos", objeto_service.listar_fotos, id_objeto_foto
            ) or []
        else:
            st.caption("Informe o ID do objeto para listar as fotos cadastradas.")
        if fotos:
            linhas_fotos = [
                {"ID": f.id_anexo, "Arquivo": f.nome_arquivo, "Tipo": f.tipo_arquivo}
                for f in fotos
            ]
            st.dataframe(linhas_fotos, hide_index=True, width="stretch")
            st.caption("Use o ID acima para visualizar ou baixar o arquivo na página Consultas.")
        else:
            ui.tabela_vazia(["ID", "Arquivo", "Tipo"], "Nenhuma foto carregada.")

        st.subheader("Visualizar foto salva", anchor=False)
        id_foto = ui.campo_id("ID do anexo", "obj_foto_ver_id", True)
        if st.button("Ver foto", icon=":material/visibility:", key="obj_foto_ver"):
            anexo = executar("carregar a foto", anexo_service.buscar, id_foto)
            if anexo is not None:
                st.session_state["obj_foto_selecionada"] = anexo

        foto = st.session_state.get("obj_foto_selecionada")
        if foto:
            ui.visualizar_anexo(foto, key_prefix="objeto_foto")
