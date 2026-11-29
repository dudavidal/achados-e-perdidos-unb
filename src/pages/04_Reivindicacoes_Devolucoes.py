"""Reivindicações, análise, devoluções e comprovantes.

Fluxo preservado: solicitar (Pendente) → analisar (gera Atendimento) →
devolver (só Aprovada; marca encontro e objeto como Devolvido).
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
    devolucao_service,
    encontro_service,
    funcionario_service,
    objeto_service,
    perda_service,
    reivindicacao_service,
    usuario_service,
)
from services.comum import mensagem_erro_banco

TITULO = "Reivindicações e devoluções"
DESCRICAO = (
    "Solicite a devolução de um objeto encontrado, acompanhe a análise e registre "
    "a devolução com seu comprovante."
)


def executar(acao, funcao, *args):
    try:
        return funcao(*args)
    except ValueError as erro:
        st.warning(str(erro))
    except Exception as erro:
        st.error(f"Não foi possível {acao}: {mensagem_erro_banco(erro)}")
    return None


def opcoes_encontros():
    return [
        (registro.id_registro, f"{objeto.titulo} · {registro.status}")
        for registro, objeto in encontro_service.listar({})
    ]


def opcoes_usuarios():
    return [
        (usuario.id_usuario, f"{usuario.nome} · {usuario.email}")
        for usuario in usuario_service.listar({})
    ]


def opcoes_perdas():
    return [
        (perda.id_perda, f"{objeto.titulo} · {perda.data_perda}")
        for perda, objeto in perda_service.listar({})
    ]


def opcoes_funcionarios():
    usuarios = {usuario.id_usuario: usuario for usuario in usuario_service.listar({})}
    return [
        (
            funcionario.id_funcionario,
            (
                f"{usuarios[funcionario.id_usuario].nome if funcionario.id_usuario in usuarios else 'Usuário ' + str(funcionario.id_usuario)}"
                f" · {funcionario.cargo}"
            ),
        )
        for funcionario in funcionario_service.listar()
    ]


def opcoes_reivindicacoes(status=None):
    return [
        (
            reivindicacao.id_reivindicacao,
            (
                f"Reivindicação {reivindicacao.id_reivindicacao} · "
                f"{reivindicacao.status_analise} · "
                f"{reivindicacao.descricao_comprovacao[:40]}"
            ),
        )
        for reivindicacao in reivindicacao_service.listar(status or "")
        if status is None or reivindicacao.status_analise == status
    ]


def opcoes_devolucoes():
    return [
        (
            devolucao.id_devolucao,
            f"Devolução {devolucao.id_devolucao} · {devolucao.data_devolucao}",
        )
        for devolucao in devolucao_service.listar()
    ]


def opcoes_anexos():
    return [
        (anexo.id_anexo, anexo.nome_arquivo) for anexo in anexo_service.listar()
    ]


def listar_reivindicacoes():
    usuarios = {usuario.id_usuario: usuario for usuario in usuario_service.listar({})}
    encontros = {
        item.id_registro: item for item, _ in encontro_service.listar({})
    }
    objetos = {objeto.id_objeto: objeto for objeto in objeto_service.listar({})}
    registros = []
    for reivindicacao in reivindicacao_service.listar(""):
        usuario = usuarios.get(reivindicacao.id_usuario_reclamante)
        encontro = encontros.get(reivindicacao.id_registro)
        objeto = objetos.get(encontro.id_objeto) if encontro else None
        registros.append(
            ui_crud.Registro(
                reivindicacao.id_reivindicacao,
                {
                    "Reclamante": usuario.nome if usuario else "—",
                    "Objeto": objeto.titulo if objeto else "—",
                    "Comprovação": reivindicacao.descricao_comprovacao,
                    "Análise": reivindicacao.status_analise,
                    "Solicitação": str(reivindicacao.data_solicitacao or "—"),
                },
                reivindicacao.to_dict(),
            )
        )
    return registros


def listar_devolucoes():
    funcionarios = {
        funcionario.id_funcionario: funcionario
        for funcionario in funcionario_service.listar()
    }
    reivindicacoes = {
        item.id_reivindicacao: item
        for item in reivindicacao_service.listar("")
    }
    registros = []
    for devolucao in devolucao_service.listar():
        funcionario = funcionarios.get(devolucao.id_funcionario_responsavel)
        reivindicacao = reivindicacoes.get(devolucao.id_reivindicacao)
        registros.append(
            ui_crud.Registro(
                devolucao.id_devolucao,
                {
                    "Reivindicação": (
                        f"{devolucao.id_reivindicacao} · {reivindicacao.status_analise}"
                        if reivindicacao
                        else str(devolucao.id_reivindicacao)
                    ),
                    "Responsável": funcionario.cargo if funcionario else "—",
                    "Data": str(devolucao.data_devolucao or "—"),
                    "Descrição": devolucao.descricao or "—",
                },
                devolucao.to_dict(),
            )
        )
    return registros


campos_reivindicacao = [
    ui_crud.Campo(
        "id_registro", "Encontro", tipo="opcoes", obrigatorio=True,
        opcoes=opcoes_encontros,
    ),
    ui_crud.Campo(
        "id_usuario_reclamante", "Reclamante", tipo="opcoes", obrigatorio=True,
        opcoes=opcoes_usuarios,
    ),
    ui_crud.Campo(
        "id_perda", "Perda vinculada (opcional)", tipo="opcoes",
        opcoes=opcoes_perdas, permitir_vazio=True,
    ),
    ui_crud.Campo(
        "descricao_comprovacao", "Descrição da comprovação", tipo="area",
        obrigatorio=True, max_chars=65535,
        ajuda="Modelo, cor, marca e sinais distintivos do objeto.",
    ),
]

campos_devolucao_criar = [
    ui_crud.Campo(
        "id_reivindicacao", "Reivindicação aprovada", tipo="opcoes",
        obrigatorio=True, opcoes=lambda: opcoes_reivindicacoes("Aprovada"),
    ),
    ui_crud.Campo(
        "id_funcionario_responsavel", "Funcionário responsável", tipo="opcoes",
        obrigatorio=True, opcoes=opcoes_funcionarios,
    ),
    ui_crud.Campo("descricao", "Descrição da devolução", tipo="area", max_chars=65535),
]

campos_devolucao_editar = [
    ui_crud.Campo(
        "id_funcionario_responsavel", "Funcionário responsável", tipo="opcoes",
        obrigatorio=True, opcoes=opcoes_funcionarios,
    ),
    ui_crud.Campo("descricao", "Descrição da devolução", tipo="area", max_chars=65535),
]

ui.cabecalho(TITULO, DESCRICAO)

aba_reivindicacoes, aba_analise, aba_devolucoes, aba_acompanhamento = st.tabs(
    ["Reivindicações", "Análise", "Devoluções", "Acompanhamento"]
)

with aba_reivindicacoes:
    ui_crud.crud(
        ui_crud.ConfigCRUD(
            chave="reivindicacoes",
            titulo="Reivindicações",
            descricao="Solicite, pesquise, edite e exclua pedidos de devolução.",
            colunas=["Reclamante", "Objeto", "Comprovação", "Análise", "Solicitação"],
            campos_criar=campos_reivindicacao,
            campos_editar=campos_reivindicacao,
            servico=reivindicacao_service,
            criar=reivindicacao_service.solicitar,
            listar=listar_reivindicacoes,
            filtros=[
                ui_crud.Filtro("status_analise", "Análise", list(ui.STATUS_ANALISE))
            ],
            rotulo_registro="reivindicação",
            mensagem_vazia="Nenhuma reivindicação cadastrada.",
            placeholder_busca="Pesquise por reclamante, objeto ou comprovação",
            aviso_exclusao=(
                "Atendimento e devolução vinculados podem impedir a exclusão."
            ),
        )
    )

with aba_analise:
    with ui.cartao("analisar_reivindicacao"):
        st.subheader("Analisar reivindicação", anchor=False)
        st.caption(
            "Somente solicitações Pendentes podem ser analisadas. A ação grava o "
            "Atendimento e altera o status da reivindicação."
        )
        id_analise = ui_crud.seletor(
            "Reivindicação pendente",
            lambda: opcoes_reivindicacoes("Pendente"),
            "reiv_analise_id",
            "— Selecione uma solicitação pendente —",
        )
        id_func_analise = ui_crud.seletor(
            "Funcionário que analisou", opcoes_funcionarios, "reiv_analise_func"
        )
        observacao = st.text_area("Observação da análise", key="reiv_analise_obs")
        col_aprovar, col_recusar = st.columns(2)
        with col_aprovar:
            aprovar = st.button(
                "Aprovar", icon=":material/check:", type="primary", width="stretch",
                disabled=id_analise is None or id_func_analise is None,
                key="reiv_aprovar",
            )
        with col_recusar:
            recusar = st.button(
                "Recusar", icon=":material/close:", width="stretch",
                disabled=id_analise is None or id_func_analise is None,
                key="reiv_recusar",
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
                st.success(
                    f"Reivindicação {resultado}. Atendimento {id_atendimento} registrado."
                )

with aba_devolucoes:
    ui_crud.crud(
        ui_crud.ConfigCRUD(
            chave="devolucoes",
            titulo="Devoluções",
            descricao="Registre, pesquise, edite e exclua devoluções aprovadas.",
            colunas=["Reivindicação", "Responsável", "Data", "Descrição"],
            campos_criar=campos_devolucao_criar,
            campos_editar=campos_devolucao_editar,
            servico=devolucao_service,
            criar=devolucao_service.registrar,
            listar=listar_devolucoes,
            rotulo_registro="devolução",
            mensagem_vazia="Nenhuma devolução registrada.",
            placeholder_busca="Pesquise por reivindicação, responsável ou descrição",
            aviso_exclusao="Comprovantes anexados podem impedir a exclusão.",
        )
    )

    with ui.cartao("comprovante_devolucao"):
        st.subheader("Comprovante da devolução", anchor=False)
        id_devolucao = ui_crud.seletor(
            "Devolução", opcoes_devolucoes, "dev_anexo_devolucao"
        )
        arquivo = st.file_uploader(
            "Comprovante (imagem ou PDF)",
            type=["png", "jpg", "jpeg", "pdf"],
            key="dev_anexo_upload",
        )
        if arquivo is not None:
            st.caption(f"Arquivo selecionado: {arquivo.name}.")
        anexar = st.button(
            "Anexar comprovante", icon=":material/attach_file:", type="primary",
            disabled=id_devolucao is None or arquivo is None,
            key="dev_anexar",
        )
        if anexar:
            # O arquivo é gravado como LONGBLOB na tabela Anexo.
            id_anexo = executar(
                "anexar o comprovante",
                devolucao_service.anexar_comprovante,
                id_devolucao,
                arquivo,
            )
            if id_anexo:
                st.success(f"Comprovante salvo no banco com o ID {id_anexo}.")

        st.divider()
        st.subheader("Comprovantes salvos", anchor=False)
        if id_devolucao is None:
            st.caption("Selecione uma devolução para listar os comprovantes.")
            anexos_dev = []
        else:
            anexos_dev = executar(
                "listar os comprovantes",
                anexo_service.listar,
                "",
                id_devolucao,
                "",
            ) or []
        if anexos_dev:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "ID": anexo.id_anexo,
                            "Arquivo": anexo.nome_arquivo,
                            "Tipo": anexo.tipo_arquivo,
                            "Bytes": len(anexo.arquivo),
                        }
                        for anexo in anexos_dev
                    ]
                ),
                hide_index=True,
                width="stretch",
            )
        else:
            ui.tabela_vazia(
                ["ID", "Arquivo", "Tipo", "Bytes"],
                "Nenhum comprovante listado para esta devolução.",
            )

        id_anexo = ui_crud.seletor(
            "Comprovante para visualizar", opcoes_anexos,
            "dev_anexo_visualizar", "— Selecione um comprovante —",
        )
        if id_anexo is None:
            st.caption("Selecione um comprovante para abrir ou baixar o arquivo.")
        else:
            anexo = executar(
                "carregar o comprovante", anexo_service.buscar, id_anexo
            )
            if anexo is not None:
                ui.visualizar_anexo(anexo, key_prefix="devolucao_anexo")

with aba_acompanhamento:
    with ui.cartao("historico_reivindicacao"):
        st.subheader("Histórico de status", anchor=False)
        st.caption(
            "O HistoricoStatus é preenchido pelo trigger previsto em "
            "sql/04_triggers.sql. Até lá, as alterações manuais não geram linhas."
        )
        id_registro_historico = ui_crud.seletor(
            "Encontro", opcoes_encontros, "reiv_historico_encontro"
        )
        if id_registro_historico is None:
            st.caption("Selecione um encontro para consultar o histórico.")
            historico = []
        else:
            historico = executar(
                "consultar o histórico",
                encontro_service.listar_historico,
                id_registro_historico,
            ) or []
        if historico:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "De": item.status_anterior,
                            "Para": item.status_novo,
                            "Funcionário": str(item.id_funcionario or "-"),
                            "Data": item.data_alteracao,
                        }
                        for item in historico
                    ]
                ),
                hide_index=True,
                width="stretch",
            )
        else:
            ui.tabela_vazia(
                ["De", "Para", "Funcionário", "Data"],
                "Nenhuma alteração de status carregada.",
            )
