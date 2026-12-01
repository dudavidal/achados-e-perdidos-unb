"""Página inicial do SIPA-UnB."""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui

LOGO_PATH = BASE_DIR / "assets" / "logo_unb.jpg"
TITULO = "Início"
DESCRICAO = (
    "Sistema de Achados e Perdidos da UnB para registrar, localizar e devolver "
    "objetos nos campi da universidade."
)

AREAS = [
    ("pages/01_Usuarios_Funcionarios.py", "Usuários e funcionários", ":material/groups:", "usuarios"),
    ("pages/02_Objetos.py", "Objetos", ":material/inventory_2:", "objetos"),
    ("pages/03_Registros.py", "Registros", ":material/edit:", "registros"),
    (
        "pages/04_Reivindicacoes_Devolucoes.py",
        "Reivindicações e devoluções",
        ":material/assignment:",
        "operacoes",
    ),
    ("pages/05_Cadastros_Auxiliares.py", "Cadastros auxiliares", ":material/category:", "auxiliares"),
    ("pages/06_Consultas.py", "Consultas", ":material/bar_chart:", "consultas"),
    ("pages/07_Objetos_do_Banco.py", "Objetos do banco", ":material/storage:", "objetos_banco"),
]

ui.cabecalho(TITULO, DESCRICAO)

with st.container(key="inicio_brand", height="stretch"):
    col_logo, col_texto = st.columns([1, 3], vertical_alignment="center")
    with col_logo:
        if LOGO_PATH.exists():
            st.image(
                str(LOGO_PATH),
                width=220,
                alt="Logotipo horizontal da Universidade de Brasília",
            )
    with col_texto:
        st.title("Achados e Perdidos UnB", anchor=False)
        st.write(
            "Centralize registros de objetos perdidos e encontrados e acompanhe "
            "reivindicações e devoluções."
        )

with ui.cartao("inicio_passos"):
    st.subheader("Como usar a interface", anchor=False)
    st.markdown(
        "1. Cadastre os dados auxiliares (categorias, locais e postos).\n"
        "2. Cadastre usuários e vincule funcionários.\n"
        "3. Registre objetos, perdas e encontros.\n"
        "4. Acompanhe reivindicações, devoluções e consultas."
    )
    st.caption("Use o menu lateral para alternar entre as áreas.")

with st.container(key="inicio_secao_areas"):
    st.subheader("Áreas do sistema", anchor=False)

colunas = st.columns(2)
for indice, (caminho, rotulo, icone, chave) in enumerate(AREAS):
    with colunas[indice % 2]:
        with st.container(key=f"inicio_area_{chave}"):
            st.page_link(caminho, label=rotulo, icon=icone, width="stretch")
