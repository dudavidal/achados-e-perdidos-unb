"""Registro de objetos encontrados, com opção de entrega anônima."""

from pathlib import Path
import sys

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import sessao
import ui
from repositories import memoria

TITULO = "Registrar encontro"
DESCRICAO = "Registre um objeto entregue em um posto de coleta. A identidade de quem encontrou pode ser omitida."

ui.configurar(TITULO, DESCRICAO, ":material/search:")
ui.navegacao()
ui.cabecalho(TITULO, DESCRICAO)

sessao.exigir_login()

categorias = {
    c["nome_categoria"]: c["id_categoria"] for c in memoria.listar_categorias()
}
postos = {
    f"{p['nome_posto']} — {p['campus']}": p["id_posto"]
    for p in memoria.listar_postos()
}
funcionarios = {
    f"#{f['id_funcionario']} — {f['nome']} ({f['posto']})": f["id_funcionario"]
    for f in memoria.listar_funcionarios_detalhados()
}

col_objeto, col_entrega = st.columns(2)

with col_objeto:
    with ui.card("dados_encontro"):
        st.subheader("Dados do objeto", anchor=False)
        with st.form("form_encontro_objeto"):
            titulo = st.text_input("Título *", key="enc_titulo")
            categoria = st.selectbox("Categoria *", list(categorias), key="enc_categoria")
            descricao = st.text_area("Descrição", key="enc_descricao")
            col_marca, col_cor = st.columns(2)
            with col_marca:
                marca = st.text_input("Marca", key="enc_marca")
            with col_cor:
                cor = st.text_input("Cor", key="enc_cor")

            st.divider()
            st.subheader("Entrega", anchor=False)
            if not postos:
                st.warning("Cadastre um posto de coleta antes de registrar.")
            posto = (
                st.selectbox("Posto de coleta *", list(postos), key="enc_posto")
                if postos
                else None
            )
            if not funcionarios:
                st.warning("Vincule um funcionário antes de registrar.")
            funcionario = (
                st.selectbox(
                    "Funcionário que recebeu *",
                    list(funcionarios),
                    key="enc_funcionario",
                )
                if funcionarios
                else None
            )
            local_exato = st.text_input(
                "Local exato onde foi encontrado", key="enc_local"
            )
            anonimo = st.checkbox(
                "Entrega anônima (não registrar quem encontrou)",
                value=True,
                key="enc_anonimo",
            )
            st.caption(
                "O campo `id_usuario_encontrou` aceita NULL no esquema; "
                "`id_funcionario_recebeu` é obrigatório."
            )
            registrar = st.form_submit_button("Registrar encontro", key="enc_registrar")

        if registrar:
            if not titulo.strip():
                st.error("Informe o título do objeto.")
            elif not postos or not funcionarios:
                st.error("É necessário ter posto de coleta e funcionário cadastrados.")
            else:
                try:
                    objeto = memoria.criar_objeto(
                        {
                            "id_categoria": categorias[categoria],
                            "titulo": titulo,
                            "descricao": descricao,
                            "marca": marca,
                            "cor": cor,
                            "status": "Encontrado",
                        }
                    )
                    try:
                        registro = memoria.criar_registro_encontro(
                            {
                                "id_objeto": objeto["id_objeto"],
                                "id_usuario_encontrou": (
                                    sessao.usuario_atual()["id_usuario"]
                                    if not anonimo
                                    else None
                                ),
                                "id_posto": postos[posto],
                                "id_funcionario_recebeu": funcionarios[funcionario],
                                "local_exato_encontrado": local_exato,
                            }
                        )
                    except ValueError:
                        memoria.excluir_objeto(objeto["id_objeto"])
                        raise
                    st.success(
                        f"Encontro #{registro['id_registro']} registrado. "
                        f"Objeto #{objeto['id_objeto']}."
                    )
                    st.rerun()
                except ValueError as erro:
                    st.error(str(erro))

with col_entrega:
    with ui.card("historico_encontros"):
        st.subheader("Encontros registrados", anchor=False)
        registros = memoria.listar_registros_encontro()
        if registros:
            st.dataframe(
                [
                    {
                        "ID": r["id_registro"],
                        "Objeto": r["objeto"],
                        "Posto": r["posto"],
                        "Encontrou": r["encontrou"],
                        "Recebeu": r["recebeu"],
                        "Status": r["status"],
                    }
                    for r in registros
                ],
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("Nenhum encontro registrado.")

        with st.expander("Histórico de status"):
            opcoes = {
                f"#{r['id_registro']} — {r['objeto']}": r["id_registro"]
                for r in registros
            }
            if opcoes:
                escolhido = st.selectbox("Registro", list(opcoes), key="enc_hist_registro")
                historico = memoria.listar_historico(opcoes[escolhido])
                if historico:
                    st.dataframe(
                        [
                            {
                                "De": h["status_anterior"],
                                "Para": h["status_novo"],
                                "Data": h["data_alteracao"],
                            }
                            for h in historico
                        ],
                        hide_index=True,
                        width="stretch",
                    )
                else:
                    st.caption("Sem alterações registradas.")
            else:
                st.caption("Sem registros para consultar.")
