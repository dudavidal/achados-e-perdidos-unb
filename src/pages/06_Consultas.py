"""Consultas, histórico de status e relatórios ligados ao MySQL.

Os filtros chamam os services; os relatórios executam as consultas Q1–Q10
definidas em sql/05_dados.sql e disponíveis em services/consulta_service.py.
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
    consulta_service,
    encontro_service,
    objeto_service,
    perda_service,
    reivindicacao_service,
)
from services.comum import mensagem_erro_banco

TITULO = "Consultas"
DESCRICAO = (
    "Filtre registros, acompanhe o histórico de status e gere relatórios a "
    "partir dos dados armazenados no banco."
)


def executar(acao, funcao, *args):
    """Chama o service e mostra o erro na tela. Devolve None se der erro."""
    try:
        return funcao(*args)
    except ValueError as erro:
        st.warning(str(erro))
    except Exception as erro:
        st.error(f"Não foi possível {acao}: {mensagem_erro_banco(erro)}")
    return None


def mostrar(linhas: list[dict], colunas: list[str], mensagem: str) -> None:
    """Mostra uma tabela com dados reais ou o estado vazio padronizado."""
    if not linhas:
        ui.tabela_vazia(colunas, mensagem)
        return
    st.dataframe(pd.DataFrame(linhas), hide_index=True, width="stretch")
    st.caption(f"{len(linhas)} registro(s) encontrado(s).")


ui.cabecalho(TITULO, DESCRICAO)

aba_consultas, aba_historico, aba_anexos, aba_relatorios = st.tabs(
    ["Consultas", "Histórico de status", "Anexos", "Relatórios"]
)

with aba_consultas:
    with ui.cartao("filtros_consultas"):
        st.subheader("Filtros", anchor=False)
        col_termo, col_categoria, col_status, col_analise = st.columns(4)
        with col_termo:
            termo = st.text_input("Termo no título", key="consulta_termo")
        with col_categoria:
            id_categoria = ui.campo_id("ID da categoria", "consulta_categoria")
        with col_status:
            status = st.selectbox(
                "Status do objeto", ["Todos"] + ui.STATUS_OBJETO, key="consulta_status"
            )
        with col_analise:
            analise = st.selectbox(
                "Status da análise",
                ["Todos"] + ui.STATUS_ANALISE,
                key="consulta_analise",
            )
        col_inicial, col_final, col_botao = st.columns([1, 1, 1])
        with col_inicial:
            data_inicial = st.date_input("De", value=None, key="consulta_data_inicial")
        with col_final:
            data_final = st.date_input("Até", value=None, key="consulta_data_final")
        with col_botao:
            st.write("")
            consultar = st.button(
                "Consultar", icon=":material/search:", key="consulta_buscar"
            )

    filtros = {
        "titulo": termo,
        "id_categoria": id_categoria,
        "status": "" if status == "Todos" else status,
        "data_inicial": data_inicial,
        "data_final": data_final,
    }

    if consultar:
        objetos = executar("consultar os objetos", objeto_service.listar, filtros) or []
        encontros = executar("consultar os encontros", encontro_service.listar, filtros) or []
        perdas = executar("consultar as perdas", perda_service.listar, filtros) or []
        status_analise = "" if analise == "Todos" else analise
        reivindicacoes = executar(
            "consultar as reivindicações",
            reivindicacao_service.listar,
            status_analise,
        ) or []
        st.session_state["consulta_resultados"] = {
            "objetos": [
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
            ],
            "encontros": [
                {
                    "ID": r.id_registro,
                    "Objeto": f"{o.id_objeto} · {o.titulo}",
                    "Posto": r.id_posto,
                    "Quem encontrou": str(r.id_usuario_encontrou or "Anônimo"),
                    "Recebeu": r.id_funcionario_recebeu,
                    "Status": r.status,
                }
                for r, o in encontros
            ],
            "perdas": [
                {
                    "ID": p.id_perda,
                    "Objeto": f"{o.id_objeto} · {o.titulo}",
                    "Local": p.id_local,
                    "Usuário": p.id_usuario,
                    "Data da perda": p.data_perda,
                    "Status": p.status,
                }
                for p, o in perdas
            ],
            "reivindicacoes": [
                {
                    "ID": r.id_reivindicacao,
                    "Objeto": r.id_registro,
                    "Reclamante": r.id_usuario_reclamante,
                    "Solicitação": r.data_solicitacao,
                    "Análise": r.status_analise,
                }
                for r in reivindicacoes
            ],
        }

    resultados = st.session_state.get("consulta_resultados", {})

    with ui.cartao("resultado_objetos"):
        st.subheader("Objetos", anchor=False)
        mostrar(
            resultados.get("objetos", []),
            ["ID", "Título", "Categoria", "Marca", "Cor", "Status", "Cadastro"],
            "Nenhum objeto encontrado com esses filtros.",
        )

    with ui.cartao("resultado_encontros"):
        st.subheader("Encontros", anchor=False)
        mostrar(
            resultados.get("encontros", []),
            ["ID", "Objeto", "Posto", "Quem encontrou", "Recebeu", "Status"],
            "Nenhum encontro encontrado com esses filtros.",
        )

    with ui.cartao("resultado_perdas"):
        st.subheader("Perdas", anchor=False)
        mostrar(
            resultados.get("perdas", []),
            ["ID", "Objeto", "Local", "Usuário", "Data da perda", "Status"],
            "Nenhuma perda encontrada com esses filtros.",
        )

    with ui.cartao("resultado_reivindicacoes"):
        st.subheader("Reivindicações", anchor=False)
        mostrar(
            resultados.get("reivindicacoes", []),
            ["ID", "Objeto", "Reclamante", "Solicitação", "Análise"],
            "Nenhuma reivindicação encontrada com esses filtros.",
        )

with aba_historico:
    with ui.cartao("consulta_historico"):
        st.subheader("Histórico de status", anchor=False)
        id_registro = ui.campo_id("ID do registro de encontro", "hist_registro", True)
        if st.button("Consultar histórico", key="hist_consultar"):
            historico = executar(
                "consultar o histórico",
                encontro_service.listar_historico,
                id_registro,
            )
            if historico is not None:
                st.session_state["consulta_historico"] = [
                    {
                        "De": h.status_anterior,
                        "Para": h.status_novo,
                        "Funcionário": str(h.id_funcionario or "-"),
                        "Data": h.data_alteracao,
                    }
                    for h in historico
                ]
        mostrar(
            st.session_state.get("consulta_historico", []),
            ["De", "Para", "Funcionário", "Data"],
            "Nenhuma alteração de status encontrada para este registro.",
        )
        st.caption(
            "As alterações de status são registradas na tabela HistoricoStatus."
        )

with aba_anexos:
    with ui.cartao("consultar_anexos"):
        st.subheader("Anexos armazenados", anchor=False)
        st.caption(
            "Fotos de objetos e comprovantes de devolução ficam no banco como dados binários."
        )
        col_objeto, col_devolucao, col_nome = st.columns(3)
        with col_objeto:
            anexo_objeto = ui.campo_id("ID do objeto", "anexo_objeto")
        with col_devolucao:
            anexo_devolucao = ui.campo_id("ID da devolução", "anexo_devolucao")
        with col_nome:
            anexo_nome = st.text_input("Nome do arquivo", key="anexo_nome")
        if st.button("Buscar anexos", icon=":material/search:", key="anexo_buscar"):
            anexos = executar(
                "consultar os anexos",
                anexo_service.listar,
                anexo_objeto,
                anexo_devolucao,
                anexo_nome,
            )
            if anexos is not None:
                st.session_state["anexos_encontrados"] = [
                    {
                        "ID": a.id_anexo,
                        "Objeto": a.id_objeto or "-",
                        "Devolução": a.id_devolucao or "-",
                        "Arquivo": a.nome_arquivo,
                        "Tipo": a.tipo_arquivo,
                        "Bytes": len(a.arquivo),
                    }
                    for a in anexos
                ]

        anexos = st.session_state.get("anexos_encontrados", [])
        if anexos:
            st.dataframe(pd.DataFrame(anexos), hide_index=True, width="stretch")
            st.caption(f"{len(anexos)} anexo(s) encontrado(s).")
        else:
            ui.tabela_vazia(
                ["ID", "Objeto", "Devolução", "Arquivo", "Tipo", "Bytes"],
                "Nenhum anexo encontrado com esses filtros.",
            )

        st.subheader("Visualizar anexo", anchor=False)
        id_anexo = ui.campo_id("ID do anexo", "anexo_id_visualizar", True)
        if st.button("Ver anexo", icon=":material/visibility:", key="anexo_ver"):
            anexo = executar("carregar o anexo", anexo_service.buscar, id_anexo)
            if anexo is not None:
                st.session_state["anexo_selecionado"] = anexo

        selecionado = st.session_state.get("anexo_selecionado")
        if selecionado:
            ui.visualizar_anexo(selecionado, key_prefix="consultas_anexo")


with aba_relatorios:
    with ui.cartao("gerar_relatorio"):
        st.subheader("Relatórios", anchor=False)
        st.caption("Consultas Q1 a Q10 do script de dados, executadas no banco.")
        tipo = st.selectbox(
            "Tipo de relatório",
            consulta_service.tipos_relatorio(),
            key="relatorio_tipo",
        )
        col_inicial, col_final, col_botao = st.columns([1, 1, 1])
        with col_inicial:
            st.date_input("De", value=None, key="relatorio_inicial")
        with col_final:
            st.date_input("Até", value=None, key="relatorio_final")
        with col_botao:
            st.write("")
            if st.button(
                "Gerar relatório",
                icon=":material/bar_chart:",
                key="relatorio_gerar",
            ):
                linhas = executar("gerar o relatório", consulta_service.relatorio, tipo)
                if linhas is not None:
                    st.session_state["relatorio_gerado"] = {"tipo": tipo, "linhas": linhas}

        gerado = st.session_state.get("relatorio_gerado")
        if not gerado:
            ui.tabela_vazia(["Indicador", "Quantidade", "Período"], "Nenhum relatório gerado.")
        else:
            st.caption(f"Relatório: {gerado['tipo']}")
            linhas = gerado["linhas"]
            dataframe = pd.DataFrame(linhas)
            st.dataframe(dataframe, hide_index=True, width="stretch")
            st.caption(f"{len(linhas)} linha(s) retornada(s).")

            if tipo.startswith("Q7") and linhas:
                problemas = sum(int(l.get("problemas") or 0) for l in linhas)
                if problemas:
                    st.error(f"Foram encontrados {problemas} problemas de integridade.")
                else:
                    st.success("Todas as verificações de integridade passaram.")

            st.download_button(
                "Exportar CSV",
                data=dataframe.to_csv(index=False).encode("utf-8-sig"),
                file_name="relatorio.csv",
                mime="text/csv",
                help="Baixa o relatório exibido acima.",
                key="relatorio_exportar",
            )
