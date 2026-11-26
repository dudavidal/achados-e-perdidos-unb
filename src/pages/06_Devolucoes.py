"""Registro de devoluções e anexos (área restrita a funcionários)."""

from pathlib import Path
import sys

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import sessao
import ui
from repositories import memoria

TITULO = "Devoluções"
DESCRICAO = "Efetive devoluções de reivindicações aprovadas e anexe comprovantes."

ui.configurar(TITULO, DESCRICAO, ":material/assignment_return:")
ui.navegacao()
ui.cabecalho(TITULO, DESCRICAO)

sessao.exigir_funcionario()

funcionario = memoria.buscar_funcionario_por_usuario(
    sessao.usuario_atual()["id_usuario"]
)
funcionarios = {
    f"#{f['id_funcionario']} — {f['nome']} ({f['posto']})": f["id_funcionario"]
    for f in memoria.listar_funcionarios_detalhados()
}
aprovadas = memoria.listar_aprovadas_sem_devolucao()

col_form, col_lista = st.columns(2)

with col_form:
    with ui.card("registrar_devolucao"):
        st.subheader("Registrar devolução", anchor=False)
        st.caption(
            "`Devolucao.id_reivindicacao` é UNIQUE: cada reivindicação gera no máximo "
            "uma devolução."
        )
        with st.form("form_devolucao"):
            opcoes = {
                f"#{r['id_reivindicacao']} — {r['objeto']} ({r['reclamante']})": r[
                    "id_reivindicacao"
                ]
                for r in aprovadas
            }
            if opcoes:
                escolhida = st.selectbox(
                    "Reivindicação aprovada *", list(opcoes), key="dev_reivindicacao"
                )
            else:
                escolhida = None
                st.info("Não há reivindicações aprovadas aguardando devolução.")

            indice_func = 0
            if funcionario:
                rotulo_atual = next(
                    (
                        rotulo
                        for rotulo, id_f in funcionarios.items()
                        if id_f == funcionario["id_funcionario"]
                    ),
                    None,
                )
                if rotulo_atual in funcionarios:
                    indice_func = list(funcionarios).index(rotulo_atual)
            responsavel = st.selectbox(
                "Funcionário responsável *",
                list(funcionarios),
                index=indice_func,
                key="dev_responsavel",
            )
            descricao = st.text_area("Descrição da devolução", key="dev_descricao")
            registrar = st.form_submit_button("Registrar devolução", key="dev_registrar")

        if registrar and escolhida:
            try:
                memoria.criar_devolucao(
                    {
                        "id_reivindicacao": opcoes[escolhida],
                        "id_funcionario_responsavel": funcionarios[responsavel],
                        "descricao": descricao,
                    }
                )
                st.success("Devolução registrada.")
                st.rerun()
            except ValueError as erro:
                st.error(str(erro))

with col_lista:
    with ui.card("lista_devolucoes"):
        st.subheader("Devoluções registradas", anchor=False)
        devolucoes = memoria.listar_devolucoes()
        if devolucoes:
            st.dataframe(
                [
                    {
                        "ID": d["id_devolucao"],
                        "Reivindicação": d["reivindicacao"],
                        "Responsável": d["funcionario"],
                        "Data": d["data_devolucao"],
                        "Descrição": d["descricao"] or "—",
                    }
                    for d in devolucoes
                ],
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("Nenhuma devolução registrada.")

with ui.card("anexos_devolucao"):
    st.subheader("Anexos da devolução", anchor=False)
    opcoes_dev = {
        f"#{d['id_devolucao']} — reivindicação {d['reivindicacao']}": d[
            "id_devolucao"
        ]
        for d in memoria.listar_devolucoes()
    }
    if not opcoes_dev:
        st.info("Registre uma devolução antes de anexar arquivos.")
    else:
        escolhida_dev = st.selectbox(
            "Devolução", list(opcoes_dev), key="dev_anexo_alvo"
        )
        id_dev = opcoes_dev[escolhida_dev]
        anexos = memoria.listar_anexos_devolucao(id_dev)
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
            st.caption("Nenhum anexo para esta devolução.")

        with st.form("form_anexo_devolucao"):
            arquivo = st.file_uploader(
                "Comprovante (imagem ou PDF)",
                type=["png", "jpg", "jpeg", "pdf"],
                key="dev_anexo_upload",
            )
            enviar = st.form_submit_button("Anexar", key="dev_anexo_enviar")

        if enviar:
            if arquivo is None:
                st.warning("Selecione um arquivo.")
            else:
                try:
                    memoria.anexar_devolucao(
                        id_dev,
                        bytes(arquivo.getbuffer()),
                        arquivo.name,
                        arquivo.type or "application/octet-stream",
                    )
                    st.success("Anexo registrado.")
                    st.rerun()
                except ValueError as erro:
                    st.error(str(erro))
