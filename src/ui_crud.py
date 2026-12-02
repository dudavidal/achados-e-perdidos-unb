"""Componentes reutilizáveis para as telas de CRUD.

Usa somente componentes nativos do Streamlit: barra de pesquisa, filtros,
tabela com seleção de linha, botões de cadastrar/editar/excluir e diálogos
formulário. Nenhuma função desta camada acessa o banco diretamente: as
operações são injetadas pelas páginas através de ``ConfigCRUD`` (services).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any, Callable

import pandas as pd
import streamlit as st

import ui
from services.comum import mensagem_erro_banco

Opcoes = list[Any] | Callable[[], list[Any]]


@dataclass
class Campo:
    """Campo do formulário de cadastro/edição.

    ``opcoes`` recebe uma lista (ou função que a devolve) de valores ou de
    pares ``(valor, rotulo)``. O valor segue para o service; o rótulo é o que
    aparece na tela, para que o usuário nunca precise digitar IDs.
    """

    chave: str
    rotulo: str
    tipo: str = "texto"  # texto, area, opcoes, data, booleano, arquivo, titulo, divisor
    obrigatorio: bool = False
    opcoes: Opcoes | None = None
    permitir_vazio: bool = False
    ajuda: str | None = None
    max_chars: int | None = None
    oculto: bool = False
    valor_fixo: Any = None
    limpar_quando: tuple[str, Any] | None = None
    fora_formulario: bool = False
    mensagem_sem_opcoes: str | None = None


@dataclass
class Filtro:
    """Filtro exibido ao lado da barra de pesquisa."""

    chave: str
    rotulo: str
    opcoes: Opcoes
    vazio_rotulo: str = "Todos"


@dataclass
class Registro:
    """Linha da tabela: ``id`` é a PK usada internamente.

    ``dados`` contém só o que aparece na tabela (com prévias curtas);
    ``detalhes`` guarda o texto completo usado na busca e no expander.
    """

    id: Any
    dados: dict[str, Any]
    brutos: dict[str, Any] = field(default_factory=dict)
    detalhes: dict[str, Any] = field(default_factory=dict)


@dataclass
class ConfigCRUD:
    """Configuração de uma listagem com CRUD completo."""

    chave: str
    titulo: str
    colunas: list[str]
    campos_criar: list[Campo]
    campos_editar: list[Campo]
    servico: Any | None = None
    permitir_criar: bool = True
    detalhes_extras: Callable[[Registro], None] | None = None
    listar: Callable[[], list[Registro]] | None = None
    buscar: Callable[[Any], Any] | None = None
    criar: Callable[[dict], Any] | None = None
    atualizar: Callable[[Any, dict], Any] | None = None
    excluir: Callable[[Any], Any] | None = None
    filtros: list[Filtro] = field(default_factory=list)
    descricao: str = ""
    rotulo_registro: str = "registro"
    mensagem_vazia: str = "Nenhum registro encontrado."
    aviso_exclusao: str = ""
    descrever_exclusao: Callable[[Any], str] | None = None
    placeholder_busca: str = "Pesquise por nome, descrição ou status"


def _operacao(cfg: ConfigCRUD, nome: str) -> Callable[..., Any]:
    funcao = getattr(cfg, nome, None)
    if funcao is None and cfg.servico is not None:
        funcao = getattr(cfg.servico, nome, None)
    if funcao is None:
        raise AttributeError(f"Operação '{nome}' não configurada em {cfg.chave}.")
    return funcao


def _resolver_opcoes(opcoes: Opcoes | None) -> list[Any]:
    if opcoes is None:
        return []
    try:
        itens = opcoes() if callable(opcoes) else opcoes
        return list(itens)
    except ValueError as erro:
        st.warning(str(erro))
    except Exception as erro:
        st.error(f"Não foi possível carregar as opções: {mensagem_erro_banco(erro)}")
    return []


def _normalizar_opcoes(itens: list[Any]) -> tuple[list[Any], dict[Any, str]]:
    """Aceita [valor, ...] ou [(valor, rotulo), ...]."""
    if itens and all(isinstance(item, tuple) and len(item) == 2 for item in itens):
        return [valor for valor, _ in itens], {valor: str(rotulo) for valor, rotulo in itens}
    return itens, {valor: str(valor) for valor in itens}


def _chave_estado(cfg: ConfigCRUD, sufixo: str) -> str:
    return f"ui_crud_{cfg.chave}_{sufixo}"


def _avisar(cfg: ConfigCRUD, mensagem: str, tipo: str = "ok") -> None:
    st.session_state[_chave_estado(cfg, "aviso")] = (tipo, mensagem)
    st.session_state.pop(f"selecao_{cfg.chave}", None)


def _limpar_formulario_por_chave(chave_cfg: str) -> None:
    """Descarta o estado dos widgets dos formulários de criar/editar.

    A chave de cada widget é a mesma para qualquer registro (o prefixo só
    distingue criar de editar). Sem limpar, ao abrir a edição de outro
    registro o formulário reaproveitaria o valor do registro anterior.
    """
    prefixos = (f"ui_crud_{chave_cfg}_form_novo", f"ui_crud_{chave_cfg}_form_edicao")
    for chave in list(st.session_state.keys()):
        if isinstance(chave, str) and chave.startswith(prefixos):
            del st.session_state[chave]


def _limpar_formulario(cfg: ConfigCRUD) -> None:
    _limpar_formulario_por_chave(cfg.chave)


def _abrir_dialogo(
    cfg: ConfigCRUD, acao: str, registro_id: Any = None, descricao: str = ""
) -> None:
    # Abre sempre com o formulário limpo: os valores atuais do registro são
    # recarregados por _formulario, sem herdar a edição anterior.
    _limpar_formulario(cfg)
    if acao == "excluir":
        st.session_state.pop(_chave_estado(cfg, "confirmacao"), None)
    st.session_state[_chave_estado(cfg, "dialogo")] = (acao, registro_id, descricao)


def _fechar_dialogo(cfg: ConfigCRUD) -> None:
    st.session_state.pop(_chave_estado(cfg, "dialogo"), None)
    st.session_state.pop("ui_crud_dialogo_chave_atual", None)
    _limpar_formulario(cfg)


def _dismiss_dialogo() -> None:
    """Fecha o diálogo ativo quando o usuário usa X, ESC ou clica fora."""
    chave = st.session_state.pop("ui_crud_dialogo_chave_atual", None)
    if chave:
        st.session_state.pop(f"ui_crud_{chave}_dialogo", None)
        _limpar_formulario_por_chave(chave)


def _renderizar_filtros(cfg: ConfigCRUD) -> dict[str, Any]:
    if not cfg.filtros:
        return {}
    valores: dict[str, Any] = {}
    colunas = st.columns(len(cfg.filtros))
    for coluna, filtro in zip(colunas, cfg.filtros):
        with coluna:
            itens, rotulos = _normalizar_opcoes(_resolver_opcoes(filtro.opcoes))
            opcoes = [None] + itens
            escolhido = st.selectbox(
                filtro.rotulo,
                opcoes,
                format_func=lambda valor: (
                    filtro.vazio_rotulo if valor is None else rotulos.get(valor, str(valor))
                ),
                key=_chave_estado(cfg, f"filtro_{filtro.chave}"),
            )
            valores[filtro.chave] = escolhido
    return valores


def seletor(
    rotulo: str, opcoes: Opcoes, chave: str, vazio: str = "— Selecione —"
) -> Any:
    """Seletor de registros por descrição, com PK guardada internamente."""
    itens, rotulos = _normalizar_opcoes(_resolver_opcoes(opcoes))
    return st.selectbox(
        rotulo,
        [None] + itens,
        format_func=lambda valor: (
            vazio if valor is None else rotulos.get(valor, str(valor))
        ),
        key=chave,
    )


def _filtrar(
    registros: list[Registro], termo: str, filtros: dict[str, Any]
) -> list[Registro]:
    termo = (termo or "").strip().lower()
    selecionados: list[Registro] = []
    for registro in registros:
        # Busca no texto cheio (detalhes/brutos), não na prévia truncada da tabela.
        texto = " | ".join(
            str(valor)
            for bloco in (registro.dados, registro.detalhes, registro.brutos)
            for valor in bloco.values()
            if valor is not None
        ).lower()
        if termo and termo not in texto:
            continue
        if any(
            chave in registro.brutos
            and valor is not None
            and str(registro.brutos[chave]) != str(valor)
            for chave, valor in filtros.items()
        ):
            continue
        selecionados.append(registro)
    return selecionados


def _valor_inicial(campo: Campo, atual: dict[str, Any] | None) -> Any:
    if atual is not None and campo.chave in atual:
        return atual[campo.chave]
    return campo.valor_fixo


def _renderizar_campo(campo: Campo, atual: dict[str, Any] | None, prefixo: str) -> None:
    if campo.tipo == "titulo":
        st.markdown(f"**{campo.rotulo}**")
        return
    if campo.tipo == "divisor":
        st.divider()
        return
    if campo.oculto:
        return

    rotulo = campo.rotulo + (" *" if campo.obrigatorio else "")
    chave = f"{prefixo}_{campo.chave}"
    valor = _valor_inicial(campo, atual)

    if campo.tipo == "area":
        st.text_area(
            rotulo,
            value="" if valor is None else str(valor),
            max_chars=campo.max_chars,
            help=campo.ajuda,
            key=chave,
        )
    elif campo.tipo == "data":
        if isinstance(valor, datetime):
            valor = valor.date()
        st.date_input(rotulo, value=valor if isinstance(valor, date) else None, key=chave)
    elif campo.tipo == "booleano":
        st.checkbox(campo.rotulo, value=bool(valor), help=campo.ajuda, key=chave)
    elif campo.tipo == "arquivo":
        st.file_uploader(
            rotulo,
            type=["png", "jpg", "jpeg", "webp"],
            help=campo.ajuda,
            key=chave,
        )
    elif campo.tipo == "opcoes":
        itens, rotulos = _normalizar_opcoes(_resolver_opcoes(campo.opcoes))
        if campo.permitir_vazio:
            opcoes: list[Any] = [None] + itens
        else:
            opcoes = itens
        if not opcoes:
            if campo.permitir_vazio:
                mensagem = campo.mensagem_sem_opcoes or (
                    f"Nenhuma opção disponível para {campo.rotulo.lower()}."
                )
                st.caption(mensagem)
                opcoes = [None]
            else:
                st.warning(f"Nenhuma opção disponível para {campo.rotulo.lower()}.")
                return
        # Valor exibido: o que já está no estado do widget (edição em
        # andamento) ou, na primeira renderização, o valor do registro.
        # Passamos apenas `index`; sem espelhar o mesmo valor em
        # st.session_state, que é a inicialização duplicada acusada pelo
        # Streamlit. Se a opção guardada deixou de existir (por exemplo, ao
        # trocar de registro ou recarregar as opções), descartamos a entrada
        # para o `index` voltar a valer.
        if chave in st.session_state and st.session_state[chave] not in opcoes:
            del st.session_state[chave]
        if chave in st.session_state:
            desejado = st.session_state[chave]
        elif valor in opcoes:
            desejado = valor
        else:
            desejado = None if campo.permitir_vazio else opcoes[0]
        st.selectbox(
            rotulo,
            opcoes,
            index=opcoes.index(desejado),
            format_func=lambda item: (
                "— Nenhum —" if item is None else rotulos.get(item, str(item))
            ),
            help=campo.ajuda,
            key=chave,
        )
    else:
        st.text_input(
            rotulo,
            value="" if valor is None else str(valor),
            max_chars=campo.max_chars,
            help=campo.ajuda,
            key=chave,
        )


def _montar_payload(campos: list[Campo], atual: dict[str, Any] | None, prefixo: str) -> dict[str, Any]:
    payload: dict[str, Any] = {}
    for campo in campos:
        if campo.tipo in ("titulo", "divisor"):
            continue
        if campo.oculto:
            payload[campo.chave] = _valor_inicial(campo, atual)
            continue
        valor = st.session_state.get(f"{prefixo}_{campo.chave}")
        if campo.tipo == "arquivo":
            # UploadedFile (ou None) precisa chegar intacto ao service.
            payload[campo.chave] = valor
            continue
        if campo.tipo == "data" and isinstance(valor, (tuple, list)):
            valor = valor[0] if valor else None
        if campo.tipo == "opcoes" and valor is None:
            valor = ""
        payload[campo.chave] = valor if valor is not None else ""

    for campo in campos:
        if campo.limpar_quando is not None:
            chave_condicao, esperado = campo.limpar_quando
            if payload.get(chave_condicao) == esperado:
                payload[campo.chave] = ""
    return payload


def _registro_atual(cfg: ConfigCRUD, registro_id: Any) -> dict[str, Any] | None:
    try:
        registro = _operacao(cfg, "buscar")(registro_id)
    except ValueError as erro:
        st.warning(str(erro))
        return None
    except Exception as erro:
        st.error(f"Não foi possível carregar o registro: {mensagem_erro_banco(erro)}")
        return None
    if registro is None:
        st.warning("Registro não encontrado.")
        return None
    if hasattr(registro, "to_dict"):
        return registro.to_dict()
    return dict(registro)


def _formulario(cfg: ConfigCRUD, registro_id: Any) -> None:
    criando = registro_id is None
    campos = cfg.campos_criar if criando else cfg.campos_editar
    prefixo = _chave_estado(cfg, "form_novo" if criando else "form_edicao")

    atual = None
    if not criando:
        atual = _registro_atual(cfg, registro_id)
        if atual is None:
            return
        st.caption(
            f"Editando: **{cfg.rotulo_registro} {registro_id}** — "
            "os dados atuais já estão preenchidos."
        )

    campos_fora = [campo for campo in campos if campo.fora_formulario and not campo.oculto]
    campos_form = [campo for campo in campos if not campo.fora_formulario or campo.oculto]
    for campo in campos_fora:
        _renderizar_campo(campo, atual, prefixo)

    with st.form(prefixo):
        for campo in campos_form:
            _renderizar_campo(campo, atual, prefixo)
        col_salvar, col_cancelar = st.columns([2, 1])
        with col_salvar:
            salvar = st.form_submit_button(
                "Salvar", type="primary", icon=":material/save:", width="stretch"
            )
        with col_cancelar:
            cancelar = st.form_submit_button("Cancelar", width="stretch")

    if cancelar:
        _fechar_dialogo(cfg)
        st.rerun()
    if salvar:
        dados = _montar_payload(campos, atual, prefixo)
        try:
            if criando:
                novo_id = _operacao(cfg, "criar")(dados)
                # registrar() de encontro/perda devolve (id_objeto, id_registro).
                id_criado = novo_id[-1] if isinstance(novo_id, (tuple, list)) else novo_id
                mensagem = (
                    f"{cfg.rotulo_registro.capitalize()} cadastrado com o ID {id_criado}."
                )
            else:
                _operacao(cfg, "atualizar")(registro_id, dados)
                mensagem = f"{cfg.rotulo_registro.capitalize()} atualizado."
            _avisar(cfg, mensagem)
            _fechar_dialogo(cfg)
            st.rerun()
        except ValueError as erro:
            st.warning(str(erro))
        except Exception as erro:
            st.error(f"Não foi possível salvar: {mensagem_erro_banco(erro)}")


@st.dialog("Cadastrar registro", width="large", on_dismiss=_dismiss_dialogo)
def dialogo_cadastrar(cfg: ConfigCRUD) -> None:
    st.session_state["ui_crud_dialogo_chave_atual"] = cfg.chave
    _formulario(cfg, None)


@st.dialog("Editar registro", width="large", on_dismiss=_dismiss_dialogo)
def dialogo_editar(cfg: ConfigCRUD, registro_id: Any) -> None:
    st.session_state["ui_crud_dialogo_chave_atual"] = cfg.chave
    _formulario(cfg, registro_id)


@st.dialog("Confirmar exclusão", on_dismiss=_dismiss_dialogo)
def dialogo_excluir(cfg: ConfigCRUD, registro_id: Any, descricao: str) -> None:
    st.session_state["ui_crud_dialogo_chave_atual"] = cfg.chave
    st.write(f"Você está prestes a excluir **{descricao}**.")
    if cfg.aviso_exclusao:
        st.caption(cfg.aviso_exclusao)

    detalhes = ""
    bloqueado = False
    if cfg.descrever_exclusao is not None:
        try:
            detalhes = cfg.descrever_exclusao(registro_id)
        except ValueError as erro:
            st.warning(str(erro))
            bloqueado = True
        except Exception as erro:
            st.error(f"Não foi possível validar a exclusão: {mensagem_erro_banco(erro)}")
            bloqueado = True
        if detalhes:
            st.info(detalhes)

    confirmado = st.checkbox(
        "Confirmo a exclusão deste registro",
        key=_chave_estado(cfg, "confirmacao"),
        disabled=bloqueado,
    )
    col_excluir, col_cancelar = st.columns(2)
    with col_excluir:
        excluir = st.button(
            "Excluir",
            type="primary",
            icon=":material/delete:",
            disabled=bloqueado or not confirmado,
            width="stretch",
        )
    with col_cancelar:
        cancelar = st.button("Cancelar", width="stretch")

    if cancelar:
        _fechar_dialogo(cfg)
        st.rerun()
    if excluir:
        try:
            if _operacao(cfg, "excluir")(registro_id):
                _avisar(cfg, f"{cfg.rotulo_registro.capitalize()} excluído.")
                _fechar_dialogo(cfg)
                st.rerun()
            st.warning("Registro não encontrado.")
        except ValueError as erro:
            st.warning(str(erro))
        except Exception as erro:
            st.error(f"Não foi possível excluir: {mensagem_erro_banco(erro)}")


def crud(cfg: ConfigCRUD) -> None:
    """Renderiza a listagem padronizada com pesquisa, filtros e ações de CRUD."""
    aviso = st.session_state.pop(_chave_estado(cfg, "aviso"), None)
    if aviso is not None:
        if aviso[0] == "ok":
            st.success(aviso[1])
        else:
            st.error(aviso[1])

    with ui.cartao(f"crud_{cfg.chave}"):
        st.subheader(cfg.titulo, anchor=False)
        if cfg.descricao:
            st.caption(cfg.descricao)

        termo = st.text_input(
            "Pesquisar",
            type="search",
            icon=":material/search:",
            placeholder=cfg.placeholder_busca,
            key=_chave_estado(cfg, "busca"),
        )
        filtros = _renderizar_filtros(cfg)

        try:
            registros = (
                cfg.listar() if cfg.listar is not None else _operacao(cfg, "listar")()
            )
            visiveis = _filtrar(registros, termo, filtros)
        except ValueError as erro:
            st.warning(str(erro))
            visiveis = []
        except Exception as erro:
            st.error(f"Não foi possível listar: {mensagem_erro_banco(erro)}")
            visiveis = []

        st.caption(f"{len(visiveis)} de {len(registros)} registro(s).")
        novo = (
            st.button(
                "Cadastrar",
                type="primary",
                icon=":material/add:",
                key=_chave_estado(cfg, "novo"),
            )
            if cfg.permitir_criar
            else False
        )

        selecionado = None
        if visiveis:
            estado = st.dataframe(
                pd.DataFrame([registro.dados for registro in visiveis]),
                hide_index=True,
                width="stretch",
                on_select="rerun",
                selection_mode="single-row",
                key=f"selecao_{cfg.chave}",
                alt=f"Tabela de {cfg.titulo.lower()}",
            )
            linhas = estado.selection.rows
            # A seleção pode ficar apontando para uma linha que deixou de
            # existir depois de um filtro, busca ou exclusão.
            if linhas and 0 <= linhas[0] < len(visiveis):
                selecionado = visiveis[linhas[0]]
                st.info(f"Selecionado: **{selecionado.dados.get(cfg.colunas[0])}**")
                if selecionado.detalhes or cfg.detalhes_extras is not None:
                    with st.expander("Detalhes do registro", key=f"detalhes_{cfg.chave}"):
                        if selecionado.detalhes:
                            st.table(
                                {
                                    chave: ("Sem informação." if valor in (None, "") else str(valor))
                                    for chave, valor in selecionado.detalhes.items()
                                },
                                border="horizontal",
                                width="content",
                                alt="Detalhes completos do registro selecionado",
                            )
                        if cfg.detalhes_extras is not None:
                            cfg.detalhes_extras(selecionado)
        else:
            ui.tabela_vazia(cfg.colunas, cfg.mensagem_vazia)

        editar = (
            st.button(
                "Editar",
                icon=":material/edit:",
                disabled=selecionado is None,
                key=_chave_estado(cfg, "editar"),
            )
            if selecionado is not None
            else False
        )
        excluir = (
            st.button(
                "Excluir",
                icon=":material/delete:",
                disabled=selecionado is None,
                key=_chave_estado(cfg, "excluir"),
            )
            if selecionado is not None
            else False
        )

    # O diálogo fica no estado da sessão para sobreviver a reruns do formulário.
    # Os botões são exclusivos e o Streamlit permite apenas um diálogo por execução.
    if novo:
        _abrir_dialogo(cfg, "criar")
    elif editar and selecionado is not None:
        _abrir_dialogo(cfg, "editar", selecionado.id)
    elif excluir and selecionado is not None:
        descricao = " · ".join(
            str(valor) for valor in list(selecionado.dados.values())[:2]
        )
        _abrir_dialogo(cfg, "excluir", selecionado.id, descricao)

    aberto = st.session_state.get(_chave_estado(cfg, "dialogo"))
    if aberto is not None:
        acao, registro_id, descricao = aberto
        if acao == "criar":
            dialogo_cadastrar(cfg)
        elif acao == "editar":
            dialogo_editar(cfg, registro_id)
        elif acao == "excluir":
            dialogo_excluir(cfg, registro_id, descricao)
