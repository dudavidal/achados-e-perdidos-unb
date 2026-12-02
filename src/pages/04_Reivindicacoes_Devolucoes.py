"""Reivindicações, análise, devoluções e comprovantes.

Fluxo preservado: solicitar (Pendente) → analisar (gera Atendimento) →
devolver (só Aprovada; marca encontro, objeto e perda vinculada).
As validações de disponibilidade também vivem nos services, não só nos
seletores desta tela.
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
    devolucao_service,
    encontro_service,
    funcionario_service,
    local_service,
    objeto_service,
    perda_service,
    posto_coleta_service,
    reivindicacao_service,
    usuario_service,
)
from services.comum import mensagem_erro_banco, validar_id

TITULO = "Reivindicações e devoluções"
DESCRICAO = (
    "Solicite a devolução de um objeto encontrado, acompanhe a análise e registre "
    "a devolução com seu comprovante."
)

DIALOGO_REIVINDICACOES = "ui_crud_reivindicacoes_dialogo"


def executar(acao, funcao, *args):
    try:
        return funcao(*args)
    except ValueError as erro:
        st.warning(str(erro))
    except Exception as erro:
        st.error(f"Não foi possível {acao}: {mensagem_erro_banco(erro)}")
    return None


def opcoes_usuarios():
    return [
        (usuario.id_usuario, f"{usuario.nome} · {usuario.email}")
        for usuario in usuario_service.listar({})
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


def opcoes_encontros():
    """Só encontros ainda não devolvidos e sem reivindicação aprovada."""
    return [
        (registro.id_registro, f"{objeto.titulo} · {registro.status}")
        for registro, objeto in reivindicacao_service.listar_encontros_disponiveis()
    ]


def id_reclamante_formulario():
    """Lê o reclamante já escolhido no diálogo de cadastro/edição."""
    aberto = st.session_state.get(DIALOGO_REIVINDICACOES)
    editando = bool(aberto and aberto[0] == "editar")
    prefixo = (
        "ui_crud_reivindicacoes_form_edicao"
        if editando
        else "ui_crud_reivindicacoes_form_novo"
    )
    id_usuario = st.session_state.get(f"{prefixo}_id_usuario_reclamante")
    if id_usuario and str(id_usuario).isdigit():
        return int(id_usuario)
    if editando:
        try:
            return reivindicacao_service.buscar(aberto[1]).id_usuario_reclamante
        except (ValueError, IndexError, TypeError):
            return None
    return None


def opcoes_perdas():
    """Perdas ativas do reclamante selecionado no formulário."""
    id_usuario = id_reclamante_formulario()
    if id_usuario is None:
        return []

    try:
        perdas = reivindicacao_service.listar_perdas_disponiveis(id_usuario)
    except Exception:
        return []

    objetos = {
        objeto.id_objeto: objeto for objeto in objeto_service.listar({})
    }
    opcoes = [
        (
            perda.id_perda,
            f"{objetos[perda.id_objeto].titulo if perda.id_objeto in objetos else 'Objeto ' + str(perda.id_objeto)} · {perda.data_perda}",
        )
        for perda in perdas
    ]

    return opcoes


def opcoes_pendentes():
    return [
        (
            item.id_reivindicacao,
            f"Reivindicação {item.id_reivindicacao} · {item.descricao_comprovacao[:40]}",
        )
        for item in reivindicacao_service.listar_pendentes()
    ]


def opcoes_aprovadas_sem_devolucao():
    return [
        (
            item.id_reivindicacao,
            f"Reivindicação {item.id_reivindicacao} · {item.descricao_comprovacao[:40]}",
        )
        for item in reivindicacao_service.listar_aprovadas_sem_devolucao()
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
    """Apenas comprovantes: anexos vinculados a uma devolução.

    Fotos de objetos também ficam na tabela Anexo, mas com id_devolucao nulo;
    elas não devem aparecer no seletor de comprovantes.
    """
    return [
        (anexo.id_anexo, anexo.nome_arquivo)
        for anexo in anexo_service.listar()
        if anexo.id_devolucao is not None
    ]


def listar_reivindicacoes():
    usuarios = {usuario.id_usuario: usuario for usuario in usuario_service.listar({})}
    encontros = {
        item.id_registro: item for item, _ in encontro_service.listar({})
    }
    objetos = {objeto.id_objeto: objeto for objeto in objeto_service.listar({})}
    registros = []
    for reivindicacao in reivindicacao_service.listar_todas():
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
        for item in reivindicacao_service.listar_todas()
    }
    encontros = {
        item.id_registro: item for item, _ in encontro_service.listar({})
    }
    objetos = {objeto.id_objeto: objeto for objeto in objeto_service.listar({})}
    registros = []
    for devolucao in devolucao_service.listar():
        funcionario = funcionarios.get(devolucao.id_funcionario_responsavel)
        reivindicacao = reivindicacoes.get(devolucao.id_reivindicacao)
        encontro = encontros.get(reivindicacao.id_registro) if reivindicacao else None
        objeto = objetos.get(encontro.id_objeto) if encontro else None
        registros.append(
            ui_crud.Registro(
                devolucao.id_devolucao,
                {
                    "Reivindicação": (
                        f"{devolucao.id_reivindicacao} · {reivindicacao.status_analise}"
                        if reivindicacao
                        else str(devolucao.id_reivindicacao)
                    ),
                    "Objeto": objeto.titulo if objeto else "—",
                    "Responsável": funcionario.cargo if funcionario else "—",
                    "Data": str(devolucao.data_devolucao or "—"),
                    "Descrição": devolucao.descricao or "—",
                },
                devolucao.to_dict(),
            )
        )
    return registros


def tabela_historico(registros, colunas, mensagem):
    if not registros:
        ui.tabela_vazia(colunas, mensagem)
        return
    st.dataframe(
        pd.DataFrame([registro.dados for registro in registros]),
        hide_index=True,
        width="stretch",
        alt="Histórico completo",
    )
    st.caption(f"{len(registros)} registro(s) no histórico.")


def solicitar_validado(dados):
    """Validação da tela antes de chamar o service (que valida de novo)."""
    reivindicacao_service.validar_objeto_para_reivindicacao(dados.get("id_registro"))
    id_usuario = validar_id(
        dados.get("id_usuario_reclamante"), "ID do usuário reclamante"
    )
    id_perda = dados.get("id_perda")
    if id_perda not in (None, ""):
        reivindicacao_service.validar_perda_vinculada(id_perda, id_usuario)
    return reivindicacao_service.solicitar(dados)


def atualizar_validado(id_reivindicacao, dados):
    atual = reivindicacao_service.buscar(id_reivindicacao)
    if str(dados.get("id_registro")) != str(atual.id_registro):
        reivindicacao_service.validar_objeto_para_reivindicacao(
            dados.get("id_registro")
        )
    id_usuario = validar_id(
        dados.get("id_usuario_reclamante"), "ID do usuário reclamante"
    )
    id_perda = dados.get("id_perda")
    if id_perda not in (None, ""):
        reivindicacao_service.validar_perda_vinculada(id_perda, id_usuario)
    return reivindicacao_service.atualizar(id_reivindicacao, dados)


def analisar_validado(id_reivindicacao, id_funcionario, aprovada, observacao):
    atual = reivindicacao_service.buscar(id_reivindicacao)
    if atual.status_analise != reivindicacao_service.PENDENTE:
        raise ValueError("Somente reivindicações pendentes podem ser analisadas.")
    reivindicacao_service.validar_objeto_para_reivindicacao(atual.id_registro)
    return reivindicacao_service.analisar(
        id_reivindicacao, id_funcionario, aprovada, observacao
    )


def registrar_devolucao_validado(dados):
    devolucao_service.validar_pode_devolver(dados.get("id_reivindicacao"))
    return devolucao_service.registrar(dados)


def _valor_ou_traco(valor):
    return str(valor) if valor not in (None, "") else "—"


def carregar_detalhes_analise(id_reivindicacao):
    """Reúne encontro, objeto encontrado e perda vinculada para a análise."""
    reivindicacao = reivindicacao_service.buscar(id_reivindicacao)
    reclamante = usuario_service.buscar(reivindicacao.id_usuario_reclamante)
    encontro = encontro_service.buscar(reivindicacao.id_registro)
    objeto_encontrado = objeto_service.buscar(encontro.id_objeto)
    categoria = categoria_service.buscar(objeto_encontrado.id_categoria)
    posto = posto_coleta_service.buscar(encontro.id_posto)
    fotos_encontrado = objeto_service.listar_fotos(objeto_encontrado.id_objeto)

    perda = None
    objeto_perdido = None
    local_perda = None
    fotos_perdido = []
    if reivindicacao.id_perda:
        perda = perda_service.buscar(reivindicacao.id_perda)
        objeto_perdido = objeto_service.buscar(perda.id_objeto)
        local_perda = local_service.buscar(perda.id_local)
        fotos_perdido = objeto_service.listar_fotos(perda.id_objeto)

    return {
        "reivindicacao": reivindicacao,
        "reclamante": reclamante,
        "encontro": encontro,
        "objeto_encontrado": objeto_encontrado,
        "categoria": categoria,
        "posto": posto,
        "fotos_encontrado": fotos_encontrado,
        "perda": perda,
        "objeto_perdido": objeto_perdido,
        "local_perda": local_perda,
        "fotos_perdido": fotos_perdido,
    }


def mostrar_detalhes_analise(id_reivindicacao):
    """Mostra lado a lado o objeto encontrado e a perda declarada."""
    detalhes = executar(
        "carregar os detalhes da reivindicação",
        carregar_detalhes_analise,
        id_reivindicacao,
    )
    if not detalhes:
        return

    reivindicacao = detalhes["reivindicacao"]
    reclamante = detalhes["reclamante"]
    encontro = detalhes["encontro"]
    objeto = detalhes["objeto_encontrado"]
    categoria = detalhes["categoria"]
    posto = detalhes["posto"]
    perda = detalhes["perda"]

    nome_reclamante = (
        reclamante.nome if reclamante else reivindicacao.id_usuario_reclamante
    )
    st.markdown(f"**Reclamante:** {nome_reclamante}")
    st.markdown("**Comprovação apresentada:**")
    st.write(reivindicacao.descricao_comprovacao or "—")

    if perda is None:
        st.info(
            "Sem perda vinculada. A análise usa apenas a comprovação e a foto "
            "do objeto encontrado."
        )
    else:
        st.success(
            "Perda vinculada encontrada. Confira se descrição, local e foto "
            "correspondem ao objeto encontrado."
        )

    col_encontrado, col_perda = st.columns(2)

    with col_encontrado:
        st.subheader("Objeto encontrado", anchor=False)
        st.table(
            {
                "Título": _valor_ou_traco(objeto.titulo),
                "Descrição": _valor_ou_traco(objeto.descricao),
                "Categoria": _valor_ou_traco(
                    categoria.nome_categoria if categoria else None
                ),
                "Marca": _valor_ou_traco(objeto.marca),
                "Cor": _valor_ou_traco(objeto.cor),
                "Status": _valor_ou_traco(encontro.status),
                "Posto de coleta": _valor_ou_traco(
                    posto.nome_posto if posto else encontro.id_posto
                ),
                "Local exato": _valor_ou_traco(encontro.local_exato_encontrado),
                "Data da entrega": _valor_ou_traco(encontro.data_hora_entrega),
            },
            border="horizontal",
            width="stretch",
            alt="Dados do objeto encontrado",
        )
        if detalhes["fotos_encontrado"]:
            st.caption("Fotos do objeto encontrado")
            for foto in detalhes["fotos_encontrado"]:
                ui.visualizar_anexo(
                    foto,
                    key_prefix=(
                        f"analise_encontrado_{reivindicacao.id_reivindicacao}"
                    ),
                )
        else:
            st.caption("Sem foto cadastrada para o objeto encontrado.")

    with col_perda:
        st.subheader("Perda declarada", anchor=False)
        if perda is None:
            st.caption(
                "Nenhum registro de perda foi vinculado a esta reivindicação."
            )
        else:
            objeto_perdido = detalhes["objeto_perdido"]
            local = detalhes["local_perda"]
            st.table(
                {
                    "Data da perda": _valor_ou_traco(perda.data_perda),
                    "Local": _valor_ou_traco(
                        f"{local.campus} · {local.bloco_predio}" if local else None
                    ),
                    "Status da perda": _valor_ou_traco(perda.status),
                    "Descrição": _valor_ou_traco(perda.descricao),
                    "Objeto perdido": _valor_ou_traco(
                        objeto_perdido.titulo if objeto_perdido else None
                    ),
                    "Marca": _valor_ou_traco(
                        objeto_perdido.marca if objeto_perdido else None
                    ),
                    "Cor": _valor_ou_traco(
                        objeto_perdido.cor if objeto_perdido else None
                    ),
                },
                border="horizontal",
                width="stretch",
                alt="Dados da perda vinculada",
            )
            mesmo_objeto = perda.id_objeto == encontro.id_objeto
            if mesmo_objeto:
                st.caption(
                    "A perda se refere ao mesmo objeto do encontro; as fotos "
                    "já estão ao lado."
                )
            elif detalhes["fotos_perdido"]:
                st.caption("Fotos do objeto perdido")
                for foto in detalhes["fotos_perdido"]:
                    ui.visualizar_anexo(
                        foto,
                        key_prefix=(
                            f"analise_perdido_{reivindicacao.id_reivindicacao}"
                        ),
                    )
            else:
                st.caption("Sem foto cadastrada para o objeto perdido.")


campos_reivindicacao = [
    ui_crud.Campo(
        "id_registro", "Encontro", tipo="opcoes", obrigatorio=True,
        opcoes=opcoes_encontros,
        ajuda="Só aparecem objetos não devolvidos e sem reivindicação aprovada.",
    ),
    ui_crud.Campo(
        "id_usuario_reclamante", "Reclamante", tipo="opcoes", obrigatorio=True,
        opcoes=opcoes_usuarios, fora_formulario=True,
    ),
    ui_crud.Campo(
        "id_perda", "Perda vinculada (opcional)", tipo="opcoes",
        opcoes=opcoes_perdas, permitir_vazio=True,
        ajuda="Só aparecem perdas ativas do usuário selecionado.",
        limpar_quando=("id_usuario_reclamante", None),
        mensagem_sem_opcoes="Nenhum registro de perda disponível para este usuário",
    ),
    ui_crud.Campo(
        "descricao_comprovacao", "Descrição da comprovação", tipo="area",
        obrigatorio=True, max_chars=65535,
        ajuda="Modelo, cor, marca e sinais distintivos do objeto.",
    ),
]

campos_devolucao_editar = [
    ui_crud.Campo(
        "id_funcionario_responsavel", "Funcionário responsável", tipo="opcoes",
        obrigatorio=True, opcoes=opcoes_funcionarios,
    ),
    ui_crud.Campo("descricao", "Descrição da devolução", tipo="area", max_chars=65535),
]

ui.cabecalho(TITULO, DESCRICAO)

(
    aba_nova,
    aba_analise,
    aba_devolucao,
    aba_historico_reivindicacoes,
    aba_historico_devolucoes,
    aba_objetos,
) = st.tabs(
    [
        "Nova reivindicação",
        "Analisar reivindicação",
        "Registrar devolução",
        "Histórico de reivindicações",
        "Histórico de devoluções",
        "Consulta de objetos",
    ]
)

with aba_nova:
    ui_crud.crud(
        ui_crud.ConfigCRUD(
            chave="reivindicacoes",
            titulo="Nova reivindicação",
            descricao=(
                "Objetos encontrados que ainda não foram devolvidos e estão "
                "disponíveis. A perda vinculada só lista perdas não solucionadas "
                "do reclamante."
            ),
            colunas=["Reclamante", "Objeto", "Comprovação", "Análise", "Solicitação"],
            campos_criar=campos_reivindicacao,
            campos_editar=campos_reivindicacao,
            servico=reivindicacao_service,
            criar=solicitar_validado,
            atualizar=atualizar_validado,
            listar=listar_reivindicacoes,
            filtros=[ui_crud.Filtro("status_analise", "Análise", list(ui.STATUS_ANALISE))],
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
            "Atendimento e altera o status da reivindicação; a aprovação coloca "
            "o objeto em 'Em devolução'."
        )
        id_analise = ui_crud.seletor(
            "Reivindicação pendente",
            opcoes_pendentes,
            "reiv_analise_id",
            "— Selecione uma solicitação pendente —",
        )
        if id_analise is not None:
            mostrar_detalhes_analise(id_analise)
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
                analisar_validado,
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

with aba_devolucao:
    with ui.cartao("registrar_devolucao"):
        st.subheader("Registrar devolução", anchor=False)
        st.caption(
            "A listagem traz somente reivindicações aprovadas que ainda não "
            "possuem devolução. Ao registrar, objeto e encontro viram 'Devolvido' "
            "e a perda vinculada vira 'Perda devolvida'."
        )
        id_devolucao_reiv = ui_crud.seletor(
            "Reivindicação aprovada",
            opcoes_aprovadas_sem_devolucao,
            "dev_registrar_reiv",
            "— Selecione uma reivindicação aprovada —",
        )
        id_devolucao_func = ui_crud.seletor(
            "Funcionário responsável",
            opcoes_funcionarios,
            "dev_registrar_func",
        )
        descricao_devolucao = st.text_area(
            "Descrição da devolução", key="dev_registrar_descricao", max_chars=65535
        )
        registrar = st.button(
            "Registrar devolução",
            icon=":material/assignment_turned_in:",
            type="primary",
            width="stretch",
            disabled=id_devolucao_reiv is None or id_devolucao_func is None,
            key="dev_registrar_btn",
        )
        if registrar:
            id_devolucao = executar(
                "registrar a devolução",
                registrar_devolucao_validado,
                {
                    "id_reivindicacao": id_devolucao_reiv,
                    "id_funcionario_responsavel": id_devolucao_func,
                    "descricao": descricao_devolucao,
                },
            )
            if id_devolucao:
                st.success(f"Devolução {id_devolucao} registrada com sucesso.")

with aba_historico_reivindicacoes:
    with ui.cartao("historico_reivindicacoes"):
        st.subheader("Histórico de reivindicações", anchor=False)
        tabela_historico(
            listar_reivindicacoes(),
            ["Reclamante", "Objeto", "Comprovação", "Análise", "Solicitação"],
            "Nenhuma reivindicação cadastrada.",
        )

with aba_historico_devolucoes:
    ui_crud.crud(
        ui_crud.ConfigCRUD(
            chave="devolucoes",
            titulo="Histórico de devoluções",
            descricao=(
                "Todos os objetos já devolvidos. Edite os dados da devolução ou "
                "anexe um comprovante quando houver."
            ),
            colunas=["Reivindicação", "Objeto", "Responsável", "Data", "Descrição"],
            campos_criar=[],
            campos_editar=campos_devolucao_editar,
            servico=devolucao_service,
            permitir_criar=False,
            criar=devolucao_service.registrar,
            listar=listar_devolucoes,
            rotulo_registro="devolução",
            mensagem_vazia="Nenhuma devolução registrada.",
            placeholder_busca="Pesquise por reivindicação, objeto, responsável ou descrição",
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

with aba_objetos:
    with ui.cartao("consulta_objetos_reivindicacoes"):
        st.subheader("Consulta de objetos", anchor=False)
        status_objeto = st.selectbox(
            "Status", ["Todos"] + ui.STATUS_OBJETO, key="reiv_objetos_status"
        )
        filtros = {"status": "" if status_objeto == "Todos" else status_objeto}
        objetos = executar("consultar os objetos", objeto_service.listar, filtros) or []
        if objetos:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "ID": objeto.id_objeto,
                            "Título": objeto.titulo,
                            "Descrição": ui.previa_descricao(objeto.descricao),
                            "Marca": objeto.marca or "—",
                            "Cor": objeto.cor or "—",
                            "Status": objeto.status,
                        }
                        for objeto in objetos
                    ]
                ),
                hide_index=True,
                width="stretch",
                alt="Objetos cadastrados",
            )
            st.caption(f"{len(objetos)} objeto(s) encontrado(s).")
        else:
            ui.tabela_vazia(
                ["ID", "Título", "Descrição", "Marca", "Cor", "Status"],
                "Nenhum objeto encontrado com esse status.",
            )
