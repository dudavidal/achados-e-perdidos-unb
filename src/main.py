"""Entrypoint do SIPA-UnB: apenas configuração, marca e navegação."""

from pathlib import Path

import streamlit as st

import ui

BASE_DIR = Path(__file__).resolve().parent
LOGO_PATH = BASE_DIR / "assets" / "logo_unb.jpg"


def paginas() -> dict[str, list[st.Page]]:
    """Páginas da interface. A ordem define a página inicial exibida."""
    return {
        "Sistema": [
            st.Page(
                "pages/00_Inicio.py",
                title="Início",
                icon=":material/home:",
            ),
        ],
        "Cadastros": [
            st.Page(
                "pages/01_Usuarios_Funcionarios.py",
                title="Usuários e funcionários",
                icon=":material/groups:",
            ),
            st.Page(
                "pages/02_Objetos.py",
                title="Objetos",
                icon=":material/inventory_2:",
            ),
        ],
        "Operações": [
            st.Page(
                "pages/03_Registros.py",
                title="Registros",
                icon=":material/edit:",
            ),
            st.Page(
                "pages/04_Reivindicacoes_Devolucoes.py",
                title="Reivindicações e devoluções",
                icon=":material/assignment:",
            ),
        ],
        "Auxiliares e consultas": [
            st.Page(
                "pages/05_Cadastros_Auxiliares.py",
                title="Cadastros auxiliares",
                icon=":material/category:",
            ),
            st.Page(
                "pages/06_Consultas.py",
                title="Consultas",
                icon=":material/bar_chart:",
            ),
            st.Page(
                "pages/07_Objetos_do_Banco.py",
                title="Objetos do banco",
                icon=":material/storage:",
            ),
        ],
    }


def marca() -> None:
    with st.sidebar:
        with st.container(key="nav_brand"):
            if LOGO_PATH.exists():
                st.image(
                    str(LOGO_PATH),
                    width=150,
                    alt="Logotipo horizontal da Universidade de Brasília",
                )
            st.caption("· Achados e Perdidos")
            st.caption("Interface para a demonstração do banco de dados.")


def main() -> None:
    st.set_page_config(
        page_title="Achados e Perdidos UnB",
        page_icon=":material/search:",
        layout="wide",
    )
    ui.aplicar_estilo()

    pagina = st.navigation(paginas(), expanded=True)
    marca()
    pagina.run()
    ui.rodape()


main()
