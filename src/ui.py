"""Componentes visuais comuns do SIPA-UnB.

Apenas apresentação: cabeçalho, cartões, estado vazio de tabelas e visualização
de anexos. Os formulários e ações de CRUD usam ``ui_crud`` e chamam services;
não há SQL nem regras de negócio neste módulo.
"""

from pathlib import Path
from typing import Any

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
# RegistroPerda também pode ser marcado como Solucionado após a devolução.
STATUS_PERDA = STATUS_OBJETO + ["Solucionado"]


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


def tabela_vazia(colunas: list[str], mensagem: str) -> None:
    """Mostra o cabeçalho da tabela e um estado vazio, sem dados simulados."""
    st.dataframe(pd.DataFrame(columns=colunas), hide_index=True, width="stretch")
    st.caption(mensagem)


def previa_descricao(valor: Any | None, limite: int = 80) -> str:
    """Texto curto para tabelas; vazio vira travessão e corte ganha reticências."""
    texto = str(valor or "").strip()
    if not texto:
        return "—"
    if len(texto) <= limite:
        return texto
    return texto[: max(limite - 3, 0)].rstrip() + "..."


def detalhes_objeto(objeto, fotos=None, chave: str = "detalhes_objeto") -> None:
    """Expander com as informações completas do objeto e, se houver, as fotos."""
    with st.expander("Detalhes do objeto", key=chave):
        st.table(
            {
                "Título": str(objeto.titulo or "—"),
                "Descrição": str(objeto.descricao or "Sem descrição cadastrada."),
                "Categoria": str(getattr(objeto, "id_categoria", None) or "—"),
                "Marca": str(objeto.marca or "—"),
                "Cor": str(objeto.cor or "—"),
                "Status": str(objeto.status or "—"),
            },
            border="horizontal",
            width="content",
            alt="Informações completas do objeto selecionado",
        )
        if fotos:
            st.caption("Fotos cadastradas")
            for foto in fotos:
                visualizar_anexo(foto, key_prefix=f"{chave}_{objeto.id_objeto}")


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


def rodape() -> None:
    with st.container(key="page_footer", horizontal_alignment="center"):
        st.caption("SIPA-UnB · Projeto acadêmico — Universidade de Brasília")
