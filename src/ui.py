"""Componentes visuais do SIPA-UnB.

Este módulo contém apenas apresentação: formulários, filtros, tabelas vazias,
validação de preenchimento e mensagens de integração. Não há acesso a banco,
repositories, services, sessão ou regras de negócio.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from models.usuario import TIPOS_USUARIO

CSS_PATH = Path(__file__).resolve().parent / "assets" / "style.css"

# Valores de domínio usados apenas para montar seletores. Não são registros.
STATUS_OBJETO = [
    "Registrado",
    "Encontrado",
    "Ativo",
    "Em devolução",
    "Devolvido",
]
STATUS_ANALISE = ["Pendente", "Aprovada", "Recusada"]


def aplicar_estilo() -> None:
    """Aplica a folha de estilos atual sem alterar a paleta de cores."""
    st.html("<style>" + CSS_PATH.read_text(encoding="utf-8") + "</style>")


def cabecalho(titulo: str, descricao: str) -> None:
    with st.container(key="page_header"):
        st.title(titulo, anchor=False)
        st.caption(descricao)


def cartao(chave: str):
    """Container padronizado para agrupar conteúdo relacionado."""
    return st.container(key=f"page_card_{chave}", height="stretch")


def campo_id(
    label: str,
    chave: str,
    obrigatorio: bool = False,
    valor: str | int | None = "",
) -> str:
    """Campo de identificador; aceita valor inicial para formulários de edição."""
    return st.text_input(
        f"{label}{' *' if obrigatorio else ''}",
        value="" if valor is None else str(valor),
        placeholder="Somente números",
        key=chave,
        help="Informe o ID exibido pela consulta correspondente.",
    )


def aviso_integracao(acao: str) -> None:
    st.info(
        f"{acao}: ação preparada, mas ainda não conectada ao banco de dados. "
        "Nenhum dado foi salvo ou alterado."
    )


def validar_e_informar(
    acao: str,
    obrigatorios: dict[str, str] | None = None,
    numericos: dict[str, str] | None = None,
) -> bool:
    """Valida apenas o preenchimento visível e avisa sobre a integração pendente.

    Retorna True quando os campos foram preenchidos corretamente.
    """
    obrigatorios = obrigatorios or {}
    numericos = numericos or {}

    faltantes = [
        nome for nome, valor in obrigatorios.items() if not str(valor or "").strip()
    ]
    if faltantes:
        st.warning("Preencha os campos obrigatórios: " + ", ".join(faltantes) + ".")
        return False

    invalidos = [
        nome
        for nome, valor in numericos.items()
        if str(valor or "").strip() and not str(valor).strip().isdigit()
    ]
    if invalidos:
        st.warning("Informe apenas números em: " + ", ".join(invalidos) + ".")
        return False

    aviso_integracao(acao)
    return True


def tabela_vazia(colunas: list[str], mensagem: str) -> None:
    """Mostra o cabeçalho da tabela e um estado vazio, sem dados simulados."""
    st.dataframe(pd.DataFrame(columns=colunas), hide_index=True, width="stretch")
    st.caption(mensagem)


def visualizar_anexo(anexo, key_prefix: str = "anexo") -> None:
    if anexo is None:
        st.info("Nenhum anexo selecionado.")
        return

    dados = getattr(anexo, "arquivo", None)
    if isinstance(dados, (bytearray, memoryview)):
        dados = bytes(dados)

    if not dados:
        st.warning("O anexo não possui conteúdo binário.")
        return

    nome = getattr(anexo, "nome_arquivo", "anexo")
    tipo = (getattr(anexo, "tipo_arquivo", "") or "").lower()

    if "image" in tipo or nome.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
        st.image(dados, caption=nome)

    st.download_button(
        label=f"Baixar {nome}",
        data=dados,
        file_name=nome,
        mime=getattr(anexo, "tipo_arquivo", None) or "application/octet-stream",
        key=f"{key_prefix}_download_{getattr(anexo, 'id_anexo', nome)}",
    )


def confirmar_exclusao(chave: str, rotulo: str = "Excluir") -> bool:
    """Confirmação visual antes de excluir um registro."""
    confirmado = st.checkbox("Confirmo a exclusão deste registro", key=f"conf_{chave}")
    return st.button(
        rotulo,
        icon=":material/delete:",
        disabled=not confirmado,
        key=f"btn_excluir_{chave}",
    )


def rodape() -> None:
    with st.container(key="page_footer", horizontal_alignment="center"):
        st.caption("SIPA-UnB · Projeto acadêmico — Universidade de Brasília")
