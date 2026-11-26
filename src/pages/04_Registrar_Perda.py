"""Registro de objetos perdidos pelo usuário autenticado."""

from datetime import date
from pathlib import Path
import sys

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import sessao
import ui
from repositories import memoria

TITULO = "Registrar perda"
DESCRICAO = "Descreva o objeto perdido, o local e a data em que a perda ocorreu."

ui.configurar(TITULO, DESCRICAO, ":material/edit:")
ui.navegacao()
ui.cabecalho(TITULO, DESCRICAO)

sessao.exigir_login()

categorias = {
    c["nome_categoria"]: c["id_categoria"] for c in memoria.listar_categorias()
}
locais = {
    f"{l['campus']} — {l['bloco_predio']}": l["id_local"]
    for l in memoria.listar_locais()
}

col_form, col_lista = st.columns(2)

with col_form:
    with ui.card("dados_perda"):
        st.subheader("Dados da perda", anchor=False)
        with st.form("form_registrar_perda"):
            titulo = st.text_input("Título do objeto *", key="perda_titulo")
            categoria = st.selectbox("Categoria *", list(categorias), key="perda_categoria")
            descricao = st.text_area("Descrição", key="perda_descricao")
            col_marca, col_cor = st.columns(2)
            with col_marca:
                marca = st.text_input("Marca", key="perda_marca")
            with col_cor:
                cor = st.text_input("Cor", key="perda_cor")
            st.divider()
            if not locais:
                st.warning("Cadastre um local antes de registrar.")
            local = (
                st.selectbox("Local da perda *", list(locais), key="perda_local")
                if locais
                else None
            )
            data_perda = st.date_input(
                "Data em que perdeu *",
                value=date.today(),
                key="perda_data",
            )
            observacao = st.text_area(
                "Observações", key="perda_observacao"
            )
            registrar = st.form_submit_button("Registrar perda", key="perda_registrar")

        if registrar:
            if not titulo.strip():
                st.error("Informe o título do objeto.")
            elif not locais:
                st.error("É necessário ter um local cadastrado.")
            else:
                try:
                    objeto = memoria.criar_objeto(
                        {
                            "id_categoria": categorias[categoria],
                            "titulo": titulo,
                            "descricao": descricao,
                            "marca": marca,
                            "cor": cor,
                            "status": "Ativo",
                        }
                    )
                    try:
                        perda = memoria.criar_registro_perda(
                            {
                                "id_objeto": objeto["id_objeto"],
                                "id_usuario": sessao.usuario_atual()["id_usuario"],
                                "id_local": locais[local],
                                "data_perda": data_perda.isoformat(),
                                "descricao": observacao,
                            }
                        )
                    except ValueError:
                        memoria.excluir_objeto(objeto["id_objeto"])
                        raise
                    st.success(
                        f"Perda #{perda['id_perda']} registrada. "
                        f"Objeto #{objeto['id_objeto']}."
                    )
                    st.rerun()
                except ValueError as erro:
                    st.error(str(erro))

with col_lista:
    with ui.card("lista_perdas"):
        st.subheader("Perdas registradas", anchor=False)
        perdas = memoria.listar_registros_perda()
        if perdas:
            st.dataframe(
                [
                    {
                        "ID": p["id_perda"],
                        "Objeto": p["objeto"],
                        "Local": p["local"],
                        "Usuário": p["usuario"],
                        "Data da perda": p["data_perda"],
                        "Status": p["status"],
                    }
                    for p in perdas
                ],
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("Nenhuma perda registrada.")
