"""Modelo da entidade Usuario (espelho da tabela Usuario do schema)."""

from dataclasses import dataclass
from typing import Any

TIPOS_USUARIO = ("Aluno", "Servidor", "Funcionário", "Visitante")
COLUNAS = ("id_usuario", "cpf", "nome", "email", "telefone", "tipo_usuario")


@dataclass
class Usuario:
    id_usuario: int | None = None
    cpf: str | None = None
    nome: str = ""
    email: str = ""
    telefone: str | None = None
    tipo_usuario: str = ""

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "Usuario":
        """Converte uma linha do cursor em objeto de domínio."""
        return cls(
            id_usuario=row.get("id_usuario"),
            cpf=row.get("cpf") or None,
            nome=row.get("nome") or "",
            email=row.get("email") or "",
            telefone=row.get("telefone") or None,
            tipo_usuario=row.get("tipo_usuario") or "",
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas e pré-preenchimento de formulários."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
