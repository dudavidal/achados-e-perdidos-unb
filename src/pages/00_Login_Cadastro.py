import re
from pathlib import Path
import sys

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import sessao
import ui
from repositories import memoria
from repositories.usuario_repository import autenticar, cadastrar

LOGO_PATH = BASE_DIR / "assets" / "logo_unb.jpg"
CSS_PATH = BASE_DIR / "assets" / "style.css"

EMAIL_REGEX = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
TIPOS_USUARIO = ["Aluno/Servidor", "Visitante"]
VINCULOS = ["Estudante", "Servidor", "Terceirizado"]


def texto(valor: str | None) -> str:
    return (valor or "").strip()


def email_valido(email: str) -> bool:
    return bool(EMAIL_REGEX.fullmatch(texto(email)))


def campo_email(label: str, placeholder: str, key: str) -> str:
    return st.text_input(
        label,
        placeholder=placeholder,
        icon=":material/mail:",
        key=key,
    )


def campo_senha(label: str, placeholder: str, key: str) -> str:
    return st.text_input(
        label,
        type="password",
        placeholder=placeholder,
        icon=":material/lock:",
        key=key,
    )


def painel_da_marca() -> None:
    with st.container(key="auth_logo_box"):
        if LOGO_PATH.exists():
            st.image(
                str(LOGO_PATH),
                width=210,
                alt="Logotipo horizontal da Universidade de Brasília",
            )
        else:
            st.markdown("**Universidade de Brasília**")

    st.title("Achados e Perdidos", anchor=False)
    st.subheader("Perdeu algo? Vamos ajudar você a encontrar.", anchor=False)
    st.write("Registre, encontre e recupere objetos nos campos da UnB.")

    with st.container(horizontal=True, key="auth_acoes"):
        st.markdown(":material/search: Buscar")
        st.markdown(":material/place: Encontrar")
        st.markdown(":material/assignment_return: Recuperar")


def validar_login(email: str, senha: str) -> str | None:
    if not texto(email) or not texto(senha):
        return "Preencha o e-mail e a senha."
    if not email_valido(email):
        return "Informe um e-mail válido."
    return None


def aba_entrar() -> None:
    with st.form("form_entrar"):
        email = campo_email("E-mail", "seu.email@exemplo.com", "email")
        senha = campo_senha("Senha", "Digite sua senha", "senha")
        entrar = st.form_submit_button(
            "Entrar",
            type="primary",
            width="stretch",
            key="btn_entrar",
        )

    if entrar:
        erro = validar_login(email, senha)
        if erro:
            st.warning(erro)
        elif autenticar(texto(email), senha):
            # A autenticação definitiva ainda retorna False; quando o repositories
            # definitivo passar a validar credenciais, a sessão é iniciada aqui.
            usuario = memoria.buscar_usuario_por_email(texto(email))
            if usuario:
                sessao.entrar(usuario["id_usuario"])
                st.success("Login efetivado.")
                st.page_link("main.py", label="Ir para a página inicial", icon=":material/home:")
            else:
                st.error("Usuário autenticado, mas não localizado para iniciar a sessão.")
        else:
            st.info("Login não efetivado: banco de dados ainda não integrado.")


def validar_cadastro(
    nome: str,
    email: str,
    matricula: str,
    eh_unb: bool,
    senha: str,
    confirmar: str,
) -> str | None:
    if not texto(nome) or not texto(email) or (eh_unb and not texto(matricula)):
        if eh_unb:
            return "Preencha nome, e-mail e matrícula ou SIAPE."
        return "Preencha nome e e-mail."
    if not email_valido(email):
        return "Informe um e-mail válido."
    if eh_unb and not texto(matricula).isdigit():
        return "Matrícula ou SIAPE deve conter apenas números."
    if len(texto(senha)) < 8:
        return "A senha deve ter ao menos 8 caracteres."
    if senha != confirmar:
        return "As senhas não coincidem."
    return None


def aba_cadastrar() -> None:
    tipo_pessoa = st.segmented_control(
        "Você é da UnB?",
        TIPOS_USUARIO,
        default=TIPOS_USUARIO[0],
        required=True,
        key="tipo_pessoa",
    ) or TIPOS_USUARIO[0]
    eh_unb = tipo_pessoa == TIPOS_USUARIO[0]

    with st.form("form_cadastrar"):
        nome = st.text_input(
            "Nome completo",
            placeholder="Nome completo",
            icon=":material/person:",
            key="nome",
        )
        matricula = ""
        vinculo = "Visitante"

        if eh_unb:
            col_email, col_matricula = st.columns(2)
            with col_email:
                email_cadastro = campo_email(
                    "E-mail institucional", "seu.nome@unb.br", "email_cadastro"
                )
            with col_matricula:
                matricula = st.text_input(
                    "Matrícula ou SIAPE",
                    placeholder="Somente números",
                    icon=":material/badge:",
                    key="matricula",
                )
            vinculo = st.selectbox("Vínculo com a UnB", VINCULOS, key="vinculo")
        else:
            email_cadastro = campo_email(
                "E-mail", "seu.email@exemplo.com", "email_cadastro"
            )

        col_senha, col_confirmar = st.columns(2)
        with col_senha:
            senha_cadastro = campo_senha("Senha", "Crie uma senha", "senha_cadastro")
        with col_confirmar:
            confirmar_senha = campo_senha(
                "Confirmar senha", "Repita a senha", "confirmar_senha"
            )

        with st.container(key="auth_hint"):
            st.caption("A senha deve conter ao menos oito caracteres.")

        cadastrar_btn = st.form_submit_button(
            "Cadastrar",
            type="primary",
            width="stretch",
            key="btn_cadastrar",
        )

    if cadastrar_btn:
        erro = validar_cadastro(
            nome,
            email_cadastro,
            matricula,
            eh_unb,
            senha_cadastro,
            confirmar_senha,
        )
        if erro:
            st.warning(erro)
        elif cadastrar(
            {
                "nome": texto(nome),
                "email": texto(email_cadastro),
                "matricula": texto(matricula),
                "vinculo": vinculo,
                "senha": senha_cadastro,
            }
        ):
            st.success("Cadastro efetivado.")
        else:
            st.info("Cadastro não efetivado: banco de dados ainda não integrado.")


def main() -> None:
    st.set_page_config(
        page_title="Acesso | Achados e Perdidos",
        page_icon=":material/search:",
        layout="wide",
    )
    st.html("<style>" + CSS_PATH.read_text(encoding="utf-8") + "</style>")

    with st.container(key="auth_page", height="stretch"):
        col_brand, col_form = st.columns(2, gap="large")

        with col_brand:
            with st.container(
                key="auth_brand", height="stretch", vertical_alignment="center"
            ):
                painel_da_marca()

        with col_form:
            with st.container(
                key="auth_card", height="stretch", vertical_alignment="center"
            ):
                st.title("Bem-vindo(a)", anchor=False)
                tab_entrar, tab_cadastrar = st.tabs(["Entrar", "Criar conta"])
                with tab_entrar:
                    aba_entrar()
                with tab_cadastrar:
                    aba_cadastrar()

    with st.container(key="auth_footer", horizontal_alignment="center"):
        st.page_link(
            "main.py",
            label="Voltar à página inicial",
            icon=":material/arrow_back:",
        )
        ui.painel_dev()
        st.caption("Projeto acadêmico — Universidade de Brasília")


main()
