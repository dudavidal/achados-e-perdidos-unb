"""Modelo da entidade Funcionario (espelho da tabela Funcionario do schema)."""

from dataclasses import dataclass
from typing import Any

COLUNAS = ("id_funcionario", "id_usuario", "id_posto", "matricula_servidor", "cargo")


@dataclass
class Funcionario:
    id_funcionario: int | None = None
    id_usuario: int | None = None
    id_posto: int | None = None
    matricula_servidor: str = ""
    cargo: str = ""
    # Só para exibição: vêm do JOIN com Usuario e PostoColeta na consulta.
    nome_usuario: str = ""
    nome_posto: str = ""

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "Funcionario":
        """Converte uma linha do cursor em objeto de domínio."""
        return cls(
            id_funcionario=row.get("id_funcionario"),
            id_usuario=row.get("id_usuario"),
            id_posto=row.get("id_posto"),
            matricula_servidor=row.get("matricula_servidor") or "",
            cargo=row.get("cargo") or "",
            nome_usuario=row.get("nome") or "",
            nome_posto=row.get("nome_posto") or "",
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas e pré-preenchimento de formulários."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
