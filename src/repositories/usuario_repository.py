"""Camada de persistência de usuários. A interface não escreve SQL."""

from typing import Any


def autenticar(email: str, senha: str) -> bool:
    """Consultaria o usuário no banco. Desativado até o backend existir."""
    return False


def cadastrar(dados: dict[str, Any]) -> bool:
    """Persistiria o usuário. O backend deve armazenar hash da senha."""
    return False
