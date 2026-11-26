"""Componentes visuais compartilhados pelas telas internas do SIPA-UnB."""

from pathlib import Path

import streamlit as st

import sessao
from repositories import memoria

CSS_PATH = Path(__file__).resolve().parent / "assets" / "style.css"

PAGINAS = [
    ("main.py", "Início", ":material/home:"),
    ("pages/02_Objetos.py", "Objetos", ":material/inventory_2:"),
    ("pages/08_Postos_Coleta.py", "Postos de coleta", ":material/place:"),
    ("pages/04_Registrar_Perda.py", "Registrar perda", ":material/edit:"),
    ("pages/03_Registrar_Encontro.py", "Registrar encontro", ":material/search:"),
    ("pages/05_Reivindicacoes.py", "Reivindicações", ":material/assignment:"),
    ("pages/06_Devolucoes.py", "Devoluções", ":material/assignment_return:"),
    ("pages/07_Consultas.py", "Consultas", ":material/bar_chart:"),
    ("pages/01_Usuarios.py", "Usuários", ":material/groups:"),
]


def configurar(titulo: str, descricao: str, icone: str = ":material/search:") -> None:
    st.set_page_config(
        page_title=f"{titulo} | Achados e Perdidos",
        page_icon=icone,
        layout="wide",
    )
    st.html("<style>" + CSS_PATH.read_text(encoding="utf-8") + "</style>")


def cabecalho(titulo: str, descricao: str) -> None:
    with st.container(key="page_header"):
        st.title(titulo, anchor=False)
        st.caption(descricao)


def card(chave: str):
    return st.container(key=f"page_card_{chave}", height="stretch")


def navegacao() -> None:
    with st.sidebar:
        with st.container(key="page_nav"):
            st.markdown("**SIPA-UnB**")
            st.caption("Achados e Perdidos")

            for caminho, rotulo, icone in PAGINAS:
                st.page_link(caminho, label=rotulo, icon=icone)

            usuario = sessao.usuario_atual()
            if usuario:
                st.divider()
                st.caption(f"Usuário: {usuario['nome']}")
                if st.button("Sair", icon=":material/logout:", key="nav_sair"):
                    sessao.sair()
                    st.rerun()
            else:
                st.page_link(
                    "pages/00_Login_Cadastro.py",
                    label="Entrar / Cadastrar",
                    icon=":material/login:",
                )

            painel_dev()


def painel_dev() -> None:
    """Painel isolado de teste; só aparece com SIPA_DEV_MODE=1."""
    if not sessao.modo_dev_ativo():
        return

    with st.expander("Modo desenvolvimento (isolado)"):
        usuarios = memoria.listar_usuarios()
        opcoes = {
            f"{u['nome']} — {u['tipo_usuario']}": u["id_usuario"] for u in usuarios
        }
        escolha = st.selectbox("Entrar como", list(opcoes), key="dev_usuario")
        col_entrar, col_sair = st.columns(2)

        with col_entrar:
            if st.button("Ativar sessão", key="dev_entrar"):
                sessao.entrar(opcoes[escolha])
                st.rerun()

        with col_sair:
            if st.button("Encerrar sessão", key="dev_sair"):
                sessao.sair()
                st.rerun()
