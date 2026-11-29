"""Telas de reivindicações e devoluções.

Fluxo: solicitar (Pendente) → analisar (gera Atendimento, vira Aprovada/Recusada)
→ devolver (só Aprovada; marca o encontro e o objeto como Devolvido).
"""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import pandas as pd
import streamlit as st

import ui
from services import (
    anexo_service,
    devolucao_service,
    encontro_service,
    reivindicacao_service,
)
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

        st.subheader("Comprovantes salvos", anchor=False)
        st.caption(
            "Liste os anexos da devolução e informe o ID do anexo para abrir o arquivo."
        )
        if st.button(
            "Listar comprovantes",
            icon=":material/search:",
            key="dev_listar_anexos",
        ):
            if not str(id_devolucao_anexo or "").strip():
                st.session_state["dev_anexos"] = []
                st.warning("Informe o ID da devolução para listar os comprovantes.")
            else:
                anexos = executar(
                    "listar os comprovantes",
                    anexo_service.listar,
                    "",
                    id_devolucao_anexo,
                    "",
                )
                if anexos is not None:
                    st.session_state["dev_anexos"] = [
                        {
                            "ID": a.id_anexo,
                            "Arquivo": a.nome_arquivo,
                            "Tipo": a.tipo_arquivo,
                            "Bytes": len(a.arquivo),
                        }
                        for a in anexos
                    ]

        anexos_dev = (
            st.session_state.get("dev_anexos", [])
            if str(id_devolucao_anexo or "").strip()
            else []
        )
        if anexos_dev:
            st.dataframe(pd.DataFrame(anexos_dev), hide_index=True, width="stretch")
        else:
            ui.tabela_vazia(
                ["ID", "Arquivo", "Tipo", "Bytes"],
                "Nenhum comprovante listado para esta devolução.",
            )

        id_anexo_ver = ui.campo_id("ID do anexo", "dev_anexo_ver_id", True)
        if st.button(
            "Ver comprovante",
            icon=":material/visibility:",
            key="dev_anexo_ver",
        ):
            anexo = executar(
                "carregar o comprovante", anexo_service.buscar, id_anexo_ver
            )
            if anexo is not None:
                st.session_state["dev_anexo_selecionado"] = anexo

        selecionado = st.session_state.get("dev_anexo_selecionado")
        if selecionado:
            ui.visualizar_anexo(selecionado, key_prefix="devolucao_anexo")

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


# ---------------------------------------------------------------------------
# Edição e exclusão (padrão: ID -> carregar -> alterar -> salvar)
# ---------------------------------------------------------------------------

MAPA_REIVINDICACAO = {
    "reiv_edit_registro": "id_registro",
    "reiv_edit_reclamante": "id_usuario_reclamante",
    "reiv_edit_perda": "id_perda",
    "reiv_edit_comprovacao": "descricao_comprovacao",
}
MAPA_DEVOLUCAO = {
    "dev_edit_responsavel": "id_funcionario_responsavel",
    "dev_edit_descricao": "descricao",
}


def carregar(chave_sessao, mapa_widgets, funcao, id_registro, rotulo):
    """Busca o registro e inicializa os widgets do formulário de edição."""
    try:
        dados = funcao(id_registro).to_dict()
        st.session_state[chave_sessao] = dados
        for chave, campo in mapa_widgets.items():
            valor = dados.get(campo)
            st.session_state[chave] = "" if valor is None else str(valor)
        st.info(f"{rotulo}: dados carregados. Altere os campos e salve.")
    except ValueError as erro:
        st.warning(str(erro))
    except Exception as erro:
        st.error(f"Não foi possível carregar o {rotulo}: {mensagem_erro_banco(erro)}")


with st.expander("Editar ou excluir reivindicação", expanded=False):
    with ui.cartao("edicao_reivindicacao"):
        st.subheader("Editar reivindicação", anchor=False)
        st.caption(
            "O status da análise muda apenas com Aprovar/Recusar, na aba Analisar."
        )
        id_edicao = ui.campo_id("ID da reivindicação", "reiv_edit_id", True)
        if st.button("Carregar dados", key="reiv_edit_carregar"):
            carregar(
                "reivindicacao_em_edicao",
                MAPA_REIVINDICACAO,
                reivindicacao_service.buscar,
                id_edicao,
                "Reivindicação",
            )

        atual = st.session_state.get("reivindicacao_em_edicao", {})
        if atual:
            st.caption(f"Status atual da análise: {atual.get('status_analise')}")
        with st.form("form_edicao_reivindicacao"):
            col_registro, col_reclamante = st.columns(2)
            with col_registro:
                registro_edicao = ui.campo_id(
                    "ID do registro de encontro",
                    "reiv_edit_registro",
                    True,
                    valor=atual.get("id_registro"),
                )
            with col_reclamante:
                reclamante_edicao = ui.campo_id(
                    "ID do usuário reclamante",
                    "reiv_edit_reclamante",
                    True,
                    valor=atual.get("id_usuario_reclamante"),
                )
            perda_edicao = ui.campo_id(
                "ID da perda vinculada (opcional)",
                "reiv_edit_perda",
                valor=atual.get("id_perda"),
            )
            comprovacao_edicao = st.text_area(
                "Descrição da comprovação *",
                value=atual.get("descricao_comprovacao") or "",
                key="reiv_edit_comprovacao",
            )
            salvar = st.form_submit_button(
                "Salvar alterações",
                type="primary",
                width="stretch",
                key="reiv_edit_salvar",
            )

        if salvar:
            ok = executar(
                "atualizar a reivindicação",
                reivindicacao_service.atualizar,
                id_edicao,
                {
                    "id_registro": registro_edicao,
                    "id_usuario_reclamante": reclamante_edicao,
                    "id_perda": perda_edicao,
                    "descricao_comprovacao": comprovacao_edicao,
                },
            )
            if ok:
                st.success(f"Reivindicação {id_edicao} atualizada.")
                st.session_state.pop("reivindicacao_em_edicao", None)

    with ui.cartao("exclusao_reivindicacao"):
        st.subheader("Excluir reivindicação", anchor=False)
        st.caption("Atendimento e devolução vinculados podem impedir a exclusão.")
        id_exclusao = ui.campo_id("ID da reivindicação", "reiv_excluir_id", True)
        if st.button("Ver dados", icon=":material/visibility:", key="reiv_ver_excluir"):
            try:
                registro = reivindicacao_service.buscar(id_exclusao)
                st.session_state["reivindicacao_para_excluir"] = registro.to_dict()
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                st.error(
                    f"Não foi possível carregar a reivindicação: {mensagem_erro_banco(erro)}"
                )

        alvo = st.session_state.get("reivindicacao_para_excluir", {})
        if alvo:
            st.info(
                f"ID {alvo['id_reivindicacao']} · Encontro {alvo['id_registro']} · "
                f"Reclamante {alvo['id_usuario_reclamante']} · "
                f"Análise {alvo['status_analise']}"
            )
            if ui.confirmar_exclusao("reivindicacao", "Excluir reivindicação"):
                if executar(
                    "excluir a reivindicação",
                    reivindicacao_service.excluir,
                    alvo["id_reivindicacao"],
                ):
                    st.success(f"Reivindicação {alvo['id_reivindicacao']} excluída.")
                    st.session_state.pop("reivindicacao_para_excluir", None)


with st.expander("Editar ou excluir devolução", expanded=False):
    with ui.cartao("edicao_devolucao"):
        st.subheader("Editar devolução", anchor=False)
        st.caption("A reivindicação e a data da devolução não são alteradas aqui.")
        id_edicao_dev = ui.campo_id("ID da devolução", "dev_edit_id", True)
        if st.button("Carregar dados", key="dev_edit_carregar"):
            carregar(
                "devolucao_em_edicao",
                MAPA_DEVOLUCAO,
                devolucao_service.buscar,
                id_edicao_dev,
                "Devolução",
            )

        atual_dev = st.session_state.get("devolucao_em_edicao", {})
        with st.form("form_edicao_devolucao"):
            responsavel_edicao = ui.campo_id(
                "ID do funcionário responsável",
                "dev_edit_responsavel",
                True,
                valor=atual_dev.get("id_funcionario_responsavel"),
            )
            descricao_edicao = st.text_area(
                "Descrição da devolução",
                value=atual_dev.get("descricao") or "",
                key="dev_edit_descricao",
            )
            salvar_dev = st.form_submit_button(
                "Salvar alterações",
                type="primary",
                width="stretch",
                key="dev_edit_salvar",
            )

        if salvar_dev:
            ok = executar(
                "atualizar a devolução",
                devolucao_service.atualizar,
                id_edicao_dev,
                {
                    "id_funcionario_responsavel": responsavel_edicao,
                    "descricao": descricao_edicao,
                },
            )
            if ok:
                st.success(f"Devolução {id_edicao_dev} atualizada.")
                st.session_state.pop("devolucao_em_edicao", None)

    with ui.cartao("exclusao_devolucao"):
        st.subheader("Excluir devolução", anchor=False)
        st.caption("Comprovantes anexados podem impedir a exclusão.")
        id_exclusao_dev = ui.campo_id("ID da devolução", "dev_excluir_id", True)
        if st.button("Ver dados", icon=":material/visibility:", key="dev_ver_excluir"):
            try:
                registro = devolucao_service.buscar(id_exclusao_dev)
                st.session_state["devolucao_para_excluir"] = registro.to_dict()
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                st.error(f"Não foi possível carregar a devolução: {mensagem_erro_banco(erro)}")

        alvo_dev = st.session_state.get("devolucao_para_excluir", {})
        if alvo_dev:
            st.info(
                f"ID {alvo_dev['id_devolucao']} · Reivindicação "
                f"{alvo_dev['id_reivindicacao']} · Responsável "
                f"{alvo_dev['id_funcionario_responsavel']}"
            )
            if ui.confirmar_exclusao("devolucao", "Excluir devolução"):
                if executar(
                    "excluir a devolução",
                    devolucao_service.excluir,
                    alvo_dev["id_devolucao"],
                ):
                    st.success(f"Devolução {alvo_dev['id_devolucao']} excluída.")
                    st.session_state.pop("devolucao_para_excluir", None)
