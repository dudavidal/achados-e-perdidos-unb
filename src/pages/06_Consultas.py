"""Consultas, histórico de status e relatórios ligados ao MySQL.

Mantém as consultas Q1–Q10 de sql/05_dados.sql, agora com seletores por nome
em vez de campos de ID.
"""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import pandas as pd
import streamlit as st

import ui
import ui_crud
from services import (
    anexo_service,
    categoria_service,
    consulta_service,
    devolucao_service,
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
    try:
        return funcao(*args)
    except ValueError as erro:
        st.warning(str(erro))
    except Exception as erro:
        st.error(f"Não foi possível {acao}: {mensagem_erro_banco(erro)}")
    return None


def mostrar(
    linhas: list[dict], colunas: list[str], mensagem: str, alt: str = "Resultados da consulta"
) -> None:
    if not linhas:
        ui.tabela_vazia(colunas, mensagem)
        return
    st.dataframe(pd.DataFrame(linhas), hide_index=True, width="stretch", alt=alt)
    st.caption(f"{len(linhas)} registro(s) encontrado(s).")


def opcoes_categorias():
    return [
        (categoria.id_categoria, categoria.nome_categoria)
        for categoria in categoria_service.listar()
    ]


def opcoes_objetos():
    return [
        (objeto.id_objeto, f"{objeto.titulo} · {objeto.status}")
        for objeto in objeto_service.listar({})
    ]


def opcoes_devolucoes():
    return [
        (devolucao.id_devolucao, f"Devolução {devolucao.id_devolucao}")
        for devolucao in devolucao_service.listar()
    ]


def opcoes_encontros():
    return [
        (registro.id_registro, f"{objeto.titulo} · {registro.status}")
        for registro, objeto in encontro_service.listar({})
    ]


def opcoes_anexos():
    return [(anexo.id_anexo, anexo.nome_arquivo) for anexo in anexo_service.listar()]


def montar_resultados(filtros, status_analise=""):
    """Monta as quatro tabelas de resultado a partir dos filtros informados."""
    objetos = executar("consultar os objetos", objeto_service.listar, filtros) or []
    encontros = executar("consultar os encontros", encontro_service.listar, filtros) or []
    perdas = executar("consultar as perdas", perda_service.listar, filtros) or []
    reivindicacoes = executar(
        "consultar as reivindicações", reivindicacao_service.listar, status_analise
    ) or []
    return {
        "objetos": [
            {
                "ID": objeto.id_objeto,
                "Título": objeto.titulo,
                "Descrição": ui.previa_descricao(objeto.descricao),
                "Categoria": objeto.id_categoria,
                "Marca": objeto.marca or "",
                "Cor": objeto.cor or "",
                "Status": objeto.status,
                "Cadastro": objeto.data_cadastro,
            }
            for objeto in objetos
        ],
        "encontros": [
            {
                "ID": registro.id_registro,
                "Objeto": f"{objeto.id_objeto} · {objeto.titulo}",
                "Posto": registro.id_posto,
                "Quem encontrou": str(registro.id_usuario_encontrou or "Anônimo"),
                "Recebeu": registro.id_funcionario_recebeu,
                "Status": registro.status,
            }
            for registro, objeto in encontros
        ],
        "perdas": [
            {
                "ID": perda.id_perda,
                "Objeto": f"{objeto.id_objeto} · {objeto.titulo}",
                "Local": perda.id_local,
                "Usuário": perda.id_usuario,
                "Data da perda": perda.data_perda,
                "Status": perda.status,
            }
            for perda, objeto in perdas
        ],
        "reivindicacoes": [
            {
                "ID": reivindicacao.id_reivindicacao,
                "Objeto": reivindicacao.id_registro,
                "Reclamante": reivindicacao.id_usuario_reclamante,
                "Solicitação": reivindicacao.data_solicitacao,
                "Análise": reivindicacao.status_analise,
            }
            for reivindicacao in reivindicacoes
        ],
    }


ui.cabecalho(TITULO, DESCRICAO)

aba_consultas, aba_historico, aba_anexos, aba_relatorios = st.tabs(
    ["Consultas", "Histórico de status", "Anexos", "Relatórios"]
)

with aba_consultas:
    with ui.cartao("filtros_consultas"):
        st.subheader("Filtros", anchor=False)
        col_termo, col_categoria, col_status, col_analise = st.columns(4)
        with col_termo:
            termo = st.text_input(
                "Termo no título ou descrição", type="search",
                icon=":material/search:", key="consulta_termo",
            )
        with col_categoria:
            id_categoria = ui_crud.seletor(
                "Categoria", opcoes_categorias, "consulta_categoria"
            )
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
                "Consultar", icon=":material/search:", type="primary",
                width="stretch", key="consulta_buscar",
            )

    filtros = {
        "titulo": termo,
        "descricao": termo,
        "id_categoria": "" if id_categoria is None else id_categoria,
        "status": "" if status == "Todos" else status,
        "data_inicial": data_inicial,
        "data_final": data_final,
    }

    # A tela começa mostrando todos os objetos; os filtros são aplicados ao
    # clicar em Consultar.
    if "consulta_resultados" not in st.session_state:
        st.session_state["consulta_resultados"] = montar_resultados(
            {
                "titulo": "",
                "descricao": "",
                "id_categoria": "",
                "status": "",
                "data_inicial": None,
                "data_final": None,
            }
        )

    if consultar:
        status_analise = "" if analise == "Todos" else analise
        st.session_state["consulta_resultados"] = montar_resultados(
            filtros, status_analise
        )

    resultados = st.session_state.get("consulta_resultados", {})

    with ui.cartao("resultado_objetos"):
        st.subheader("Objetos", anchor=False)
        st.caption("Todos os objetos cadastrados; use os filtros acima para reduzir a lista.")
        mostrar(
            resultados.get("objetos", []),
            ["ID", "Título", "Descrição", "Categoria", "Marca", "Cor", "Status", "Cadastro"],
            "Nenhum objeto encontrado com esses filtros.",
            alt="Objetos encontrados na consulta",
        )

    with ui.cartao("detalhes_objeto_consulta"):
        st.subheader("Detalhes do objeto", anchor=False)
        objetos_resultado = resultados.get("objetos", [])
        opcoes_objetos_resultado = [
            (linha["ID"], f"{linha['Título']} · {linha['ID']}")
            for linha in objetos_resultado
        ]
        id_detalhe = ui_crud.seletor(
            "Objeto",
            opcoes_objetos_resultado,
            "consulta_detalhe_objeto",
            "— Selecione um objeto —",
        )
        if id_detalhe is None:
            st.caption("Selecione um objeto para ver a descrição completa.")
        else:
            objeto = executar("carregar o objeto", objeto_service.buscar, id_detalhe)
            if objeto is not None:
                fotos = executar(
                    "consultar as fotos", objeto_service.listar_fotos, id_detalhe
                ) or []
                ui.detalhes_objeto(objeto, fotos, chave="consulta_detalhes_objeto")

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
        id_registro = ui_crud.seletor(
            "Encontro", opcoes_encontros, "hist_registro", "— Selecione um encontro —"
        )
        if id_registro is None:
            st.caption("Selecione um encontro para consultar o histórico.")
            historico = []
        else:
            historico = executar(
                "consultar o histórico",
                encontro_service.listar_historico,
                id_registro,
            ) or []
        mostrar(
            [
                {
                    "De": item.status_anterior,
                    "Para": item.status_novo,
                    "Funcionário": str(item.id_funcionario or "-"),
                    "Data": item.data_alteracao,
                }
                for item in historico
            ],
            ["De", "Para", "Funcionário", "Data"],
            "Nenhuma alteração de status encontrada para este encontro.",
        )

with aba_anexos:
    with ui.cartao("consultar_anexos"):
        st.subheader("Anexos armazenados", anchor=False)
        st.caption(
            "Fotos de objetos e comprovantes de devolução ficam no banco como dados binários."
        )
        col_objeto, col_devolucao, col_nome = st.columns(3)
        with col_objeto:
            anexo_objeto = ui_crud.seletor("Objeto", opcoes_objetos, "anexo_objeto")
        with col_devolucao:
            anexo_devolucao = ui_crud.seletor(
                "Devolução", opcoes_devolucoes, "anexo_devolucao"
            )
        with col_nome:
            anexo_nome = st.text_input(
                "Nome do arquivo", type="search", key="anexo_nome"
            )
        if st.button(
            "Buscar anexos", icon=":material/search:", type="primary",
            width="stretch", key="anexo_buscar",
        ):
            anexos = executar(
                "consultar os anexos",
                anexo_service.listar,
                anexo_objeto or "",
                anexo_devolucao or "",
                anexo_nome,
            )
            if anexos is not None:
                st.session_state["anexos_encontrados"] = [
                    {
                        "ID": anexo.id_anexo,
                        "Objeto": anexo.id_objeto or "-",
                        "Devolução": anexo.id_devolucao or "-",
                        "Arquivo": anexo.nome_arquivo,
                        "Tipo": anexo.tipo_arquivo,
                        "Bytes": len(anexo.arquivo),
                    }
                    for anexo in anexos
                ]

        mostrar(
            st.session_state.get("anexos_encontrados", []),
            ["ID", "Objeto", "Devolução", "Arquivo", "Tipo", "Bytes"],
            "Nenhum anexo encontrado com esses filtros.",
        )

        st.subheader("Visualizar anexo", anchor=False)
        id_anexo = ui_crud.seletor(
            "Anexo", opcoes_anexos, "anexo_id_visualizar", "— Selecione um anexo —"
        )
        if id_anexo is None:
            st.caption("Selecione um anexo para visualizar ou baixar o arquivo.")
        else:
            anexo = executar("carregar o anexo", anexo_service.buscar, id_anexo)
            if anexo is not None:
                ui.visualizar_anexo(anexo, key_prefix="consultas_anexo")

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
                type="primary",
                width="stretch",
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
