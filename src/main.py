from pathlib import Path

import streamlit as st

import sessao
import ui

BASE_DIR = Path(__file__).resolve().parent
LOGO_PATH = BASE_DIR / "assets" / "logo_unb.jpg"
CSS_PATH = BASE_DIR / "assets" / "style.css"
PAGINA_ACESSO = "pages/00_Login_Cadastro.py"

# (caminho, rótulo, ícone, chave CSS, nível de acesso)
AREAS = [
    ("pages/01_Usuarios.py", "Usuários", ":material/groups:", "usuarios", "funcionario"),
    ("pages/02_Objetos.py", "Objetos", ":material/inventory_2:", "objetos", "publico"),
    (
        "pages/03_Registrar_Encontro.py",
        "Registrar encontro",
        ":material/search:",
        "encontro",
        "usuario",
    ),
    (
        "pages/04_Registrar_Perda.py",
        "Registrar perda",
        ":material/edit:",
        "perda",
        "usuario",
    ),
    (
        "pages/05_Reivindicacoes.py",
        "Reivindicações",
        ":material/assignment:",
        "reivindicacoes",
        "usuario",
    ),
    (
        "pages/06_Devolucoes.py",
        "Devoluções",
        ":material/assignment_return:",
        "devolucoes",
        "funcionario",
    ),
    ("pages/07_Consultas.py", "Consultas", ":material/bar_chart:", "consultas", "publico"),
    (
        "pages/08_Postos_Coleta.py",
        "Postos de coleta",
        ":material/place:",
        "postos",
        "publico",
    ),
]


def area_disponivel(nivel: str) -> bool:
    if nivel == "publico":
        return True
    if nivel == "usuario":
        return sessao.logado()
    return sessao.eh_funcionario()


def cabecalho() -> None:
    with st.container(key="home_brand", height="stretch"):
        col_logo, col_titulo, _ = st.columns([1.4, 4, 1.4], vertical_alignment="center")

        with col_logo:
            if LOGO_PATH.exists():
                st.image(
                    str(LOGO_PATH),
                    width=160,
                    alt="Logotipo horizontal da Universidade de Brasília",
                )

        with col_titulo:
            st.title("Achados e Perdidos UnB", anchor=False)

        st.caption(
            "Sistema de gerenciamento de objetos perdidos e encontrados nos campi da UnB"
        )
        st.write(
            "Centralize os registros de objetos perdidos e encontrados e acompanhe "
            "reivindicações e devoluções nos campi da universidade."
        )


def cartao_de_acesso() -> None:
    usuario = sessao.usuario_atual()
    with st.container(key="home_card_acesso", height="stretch"):
        if usuario:
            st.subheader(f"Olá, {usuario['nome']}!", anchor=False)
            st.write(
                "Suas áreas estão disponíveis abaixo. Funcionários autorizados também "
                "podem efetivar devoluções e gerenciar usuários."
            )
        else:
            st.subheader("Acesse sua conta", anchor=False)
            st.write(
                "Entre ou crie sua conta para registrar perdas e achados e acompanhar "
                "suas solicitações."
            )
            with st.container(key="home_btn_acesso"):
                st.page_link(
                    PAGINA_ACESSO,
                    label="Entrar ou criar conta",
                    icon=":material/login:",
                    width="stretch",
                )


def areas_do_sistema() -> None:
    with st.container(key="home_secao_areas"):
        st.subheader("Áreas do sistema", anchor=False)

    disponiveis = [area for area in AREAS if area_disponivel(area[4])]
    colunas = st.columns(4)
    for indice, (caminho, rotulo, icone, chave, _) in enumerate(disponiveis):
        with colunas[indice % 4]:
            with st.container(key=f"home_area_{chave}"):
                st.page_link(
                    caminho,
                    label=rotulo,
                    icon=icone,
                    width="stretch",
                )


def navegacao() -> None:
    with st.sidebar:
        with st.container(key="home_nav"):
            st.title("Navegação", anchor=False)
            st.caption("Achados e Perdidos UnB")

            usuario = sessao.usuario_atual()
            if usuario:
                st.caption(f"Usuário: {usuario['nome']}")
                if st.button("Sair", icon=":material/logout:", key="home_sair"):
                    sessao.sair()
                    st.rerun()
            else:
                st.page_link(
                    PAGINA_ACESSO,
                    label="Entrar / Cadastrar",
                    icon=":material/login:",
                )

            st.page_link(
                "pages/02_Objetos.py",
                label="Objetos",
                icon=":material/inventory_2:",
            )
            st.page_link(
                "pages/07_Consultas.py",
                label="Consultas",
                icon=":material/bar_chart:",
            )
            st.page_link(
                "pages/08_Postos_Coleta.py",
                label="Postos de coleta",
                icon=":material/place:",
            )
            ui.painel_dev()


def main() -> None:
    st.set_page_config(
        page_title="Achados e Perdidos UnB",
        page_icon=":material/search:",
        layout="wide",
    )
    st.html("<style>" + CSS_PATH.read_text(encoding="utf-8") + "</style>")

    navegacao()

    with st.container(key="home_page", height="stretch"):
        cabecalho()

        cartao_de_acesso()

        areas_do_sistema()

    with st.container(key="home_footer", horizontal_alignment="center"):
        st.caption("Projeto acadêmico — Universidade de Brasília")


main()
