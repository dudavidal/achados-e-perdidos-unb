"""Controle de sessão e permissões do frontend.

Não implementa autenticação definitiva: apenas guarda o usuário ativo na sessão do
Streamlit. O modo de desenvolvimento é explícito, isolado e desabilitado por padrão.
"""

import os
from typing import Any

import streamlit as st

from repositories import memoria

CHAVE_USUARIO = "sipa_usuario_id"


def modo_dev_ativo() -> bool:
    """Só ativa com SIPA_DEV_MODE=1 no ambiente."""
    return os.getenv("SIPA_DEV_MODE", "").strip().lower() in {"1", "true", "yes"}


def entrar(id_usuario: int) -> None:
    st.session_state[CHAVE_USUARIO] = int(id_usuario)


def sair() -> None:
    st.session_state.pop(CHAVE_USUARIO, None)
    for chave in list(st.session_state):
        if chave.startswith(("form_", "filtro_", "dev_")):
            st.session_state.pop(chave, None)


def usuario_atual() -> dict[str, Any] | None:
    id_usuario = st.session_state.get(CHAVE_USUARIO)
    if id_usuario is None:
        return None
    return memoria.buscar_usuario(int(id_usuario))


def logado() -> bool:
    return usuario_atual() is not None


def eh_funcionario() -> bool:
    usuario = usuario_atual()
    if not usuario:
        return False
    return memoria.buscar_funcionario_por_usuario(usuario["id_usuario"]) is not None


def exigir_login() -> None:
    if logado():
        return
    st.warning("Faça login para acessar esta área.")
    st.page_link(
        "pages/00_Login_Cadastro.py",
        label="Ir para login ou criar conta",
        icon=":material/login:",
    )
    st.stop()


def exigir_funcionario() -> None:
    exigir_login()
    if not eh_funcionario():
        st.warning("Área restrita a funcionários autorizados.")
        st.stop()
