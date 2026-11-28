"""Telas de reivindicações e devoluções.

Fluxo: solicitar (Pendente) → analisar (gera Atendimento, vira Aprovada/Recusada)
→ devolver (só Aprovada; marca o encontro e o objeto como Devolvido).
"""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui
from services import devolucao_service, encontro_service, reivindicacao_service
from services.comum import mensagem_erro_banco

TITULO = "Reivindicações e devoluções"
DESCRICAO = (
    "Solicite a devolução de um objeto encontrado, acompanhe a análise e registre "
    "a devolução com seu comprovante."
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


ui.cabecalho(TITULO, DESCRICAO)

aba_solicitar, aba_analisar, aba_devolver, aba_acompanhar = st.tabs(
    ["Solicitar", "Analisar", "Devolver", "Acompanhar"]
)

with aba_solicitar:
    with ui.cartao("solicitar_reivindicacao"):
        st.subheader("Solicitar reivindicação", anchor=False)
        with st.form("form_solicitar_reivindicacao"):
            id_registro = ui.campo_id("ID do registro de encontro", "reiv_registro", True)
            id_reclamante = ui.campo_id("ID do usuário reclamante", "reiv_reclamante", True)
            id_perda = ui.campo_id("ID da perda vinculada (opcional)", "reiv_perda")
            comprovacao = st.text_area(
                "Descrição da comprovação *",
                placeholder="Ex.: modelo, cor, marca e sinais distintivos",
                key="reiv_comprovacao",
            )
            enviar = st.form_submit_button(
                "Enviar solicitação", type="primary", width="stretch", key="reiv_enviar"
            )

        if enviar:
            id_novo = executar(
                "enviar a solicitação",
                reivindicacao_service.solicitar,
                {
                    "id_registro": id_registro,
                    "id_usuario_reclamante": id_reclamante,
                    "id_perda": id_perda,
                    "descricao_comprovacao": comprovacao,
                },
            )
            if id_novo:
                st.success(f"Reivindicação {id_novo} enviada. Status: Pendente.")

with aba_analisar:
    with ui.cartao("analisar_reivindicacao"):
        st.subheader("Analisar reivindicação", anchor=False)
        id_analise = ui.campo_id("ID da reivindicação", "reiv_analise_id", True)
        # O Atendimento exige o funcionário que analisou (id_funcionario NOT NULL).
        id_func_analise = ui.campo_id("ID do funcionário que analisou", "reiv_analise_func", True)
        observacao = st.text_area("Observação da análise", key="reiv_analise_obs")
        col_aprovar, col_recusar = st.columns(2)
        with col_aprovar:
            aprovar = st.button(
                "Aprovar", icon=":material/check:", type="primary", width="stretch",
                key="reiv_aprovar",
            )
        with col_recusar:
            recusar = st.button(
                "Recusar", icon=":material/close:", width="stretch", key="reiv_recusar"
            )

        if aprovar or recusar:
            id_atendimento = executar(
                "analisar a reivindicação",
                reivindicacao_service.analisar,
                id_analise,
                id_func_analise,
                aprovar,
                observacao,
            )
            if id_atendimento:
                resultado = "aprovada" if aprovar else "recusada"
                st.success(f"Reivindicação {resultado}. Atendimento {id_atendimento} registrado.")

with aba_devolver:
    with ui.cartao("registrar_devolucao"):
        st.subheader("Registrar devolução", anchor=False)
        st.caption("Cada reivindicação pode gerar no máximo uma devolução.")
        with st.form("form_registrar_devolucao"):
            id_reivindicacao = ui.campo_id(
                "ID da reivindicação aprovada", "dev_reivindicacao", True
            )
            id_responsavel = ui.campo_id(
                "ID do funcionário responsável", "dev_responsavel", True
            )
            descricao = st.text_area("Descrição da devolução", key="dev_descricao")
            registrar = st.form_submit_button(
                "Registrar devolução", type="primary", width="stretch", key="dev_registrar"
            )

        if registrar:
            id_devolucao = executar(
                "registrar a devolução",
                devolucao_service.registrar,
                {
                    "id_reivindicacao": id_reivindicacao,
                    "id_funcionario_responsavel": id_responsavel,
                    "descricao": descricao,
                },
            )
            if id_devolucao:
                st.success(f"Devolução {id_devolucao} registrada. Objeto marcado como Devolvido.")

        st.subheader("Comprovante da devolução", anchor=False)
        id_devolucao_anexo = ui.campo_id("ID da devolução", "dev_anexo_id", True)
        arquivo = st.file_uploader(
            "Comprovante (imagem ou PDF)",
            type=["png", "jpg", "jpeg", "pdf"],
            key="dev_anexo_upload",
        )
        if arquivo is not None:
            st.caption(f"Arquivo selecionado: {arquivo.name}.")
        if st.button("Anexar comprovante", icon=":material/attach_file:", key="dev_anexar"):
            # O arquivo é gravado como dado binário (LONGBLOB) na tabela Anexo.
            id_anexo = executar(
                "anexar o comprovante",
                devolucao_service.anexar_comprovante,
                id_devolucao_anexo,
                arquivo,
            )
            if id_anexo:
                st.success(f"Comprovante salvo no banco com o ID {id_anexo}.")

    with ui.cartao("lista_devolucoes"):
        st.subheader("Devoluções registradas", anchor=False)
        linhas_dev = []
        if st.button("Consultar", icon=":material/search:", key="dev_consultar"):
            devolucoes = executar("consultar as devoluções", devolucao_service.listar) or []
            linhas_dev = [
                {
                    "ID": d.id_devolucao,
                    "Reivindicação": d.id_reivindicacao,
                    "Responsável": d.id_funcionario_responsavel,
                    "Data": d.data_devolucao,
                    "Descrição": d.descricao or "",
                }
                for d in devolucoes
            ]
        if linhas_dev:
            st.dataframe(linhas_dev, hide_index=True, width="stretch")
        else:
            ui.tabela_vazia(
                ["ID", "Reivindicação", "Responsável", "Data", "Descrição"],
                "Nenhuma devolução carregada.",
            )

with aba_acompanhar:
    with ui.cartao("acompanhar_reivindicacoes"):
        st.subheader("Acompanhar reivindicações", anchor=False)
        status = st.selectbox(
            "Status da análise", ["Todos"] + ui.STATUS_ANALISE, key="reiv_filtro_status"
        )
        linhas_reiv = []
        if st.button("Consultar", icon=":material/search:", key="reiv_consultar"):
            reivindicacoes = executar(
                "consultar as reivindicações",
                reivindicacao_service.listar,
                "" if status == "Todos" else status,
            ) or []
            linhas_reiv = [
                {
                    "ID": r.id_reivindicacao,
                    "Registro": r.id_registro,
                    "Reclamante": r.id_usuario_reclamante,
                    "Solicitação": r.data_solicitacao,
                    "Análise": r.status_analise,
                    "Comprovação": r.descricao_comprovacao,
                }
                for r in reivindicacoes
            ]
        if linhas_reiv:
            st.dataframe(linhas_reiv, hide_index=True, width="stretch")
        else:
            ui.tabela_vazia(
                ["ID", "Registro", "Reclamante", "Solicitação", "Análise", "Comprovação"],
                "Nenhuma reivindicação carregada.",
            )

    with ui.cartao("historico_reivindicacao"):
        st.subheader("Histórico de status", anchor=False)
        id_registro_historico = ui.campo_id(
            "ID do registro de encontro", "reiv_historico_id", True
        )
        # PENDENTE: o HistoricoStatus é preenchido pelo trigger que o grupo vai
        # criar em sql/04_triggers.sql. Até lá, esta tabela fica vazia.
        linhas_hist = []
        if st.button("Consultar histórico", key="reiv_historico_consultar"):
            historico = executar(
                "consultar o histórico",
                encontro_service.listar_historico,
                id_registro_historico,
            ) or []
            linhas_hist = [
                {
                    "De": h.status_anterior,
                    "Para": h.status_novo,
                    "Funcionário": str(h.id_funcionario or "-"),
                    "Data": h.data_alteracao,
                }
                for h in historico
            ]
        if linhas_hist:
            st.dataframe(linhas_hist, hide_index=True, width="stretch")
        else:
            ui.tabela_vazia(
                ["De", "Para", "Funcionário", "Data"],
                "Nenhuma alteração de status carregada.",
            )
