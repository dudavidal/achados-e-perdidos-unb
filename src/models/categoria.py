"""Modelo da entidade Categoria (espelho da tabela Categoria do schema)."""

from dataclasses import dataclass
from typing import Any

COLUNAS = ("id_categoria", "nome_categoria", "descricao")


@dataclass
class Categoria:
    id_categoria: int | None = None
    nome_categoria: str = ""
    descricao: str | None = None

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "Categoria":
        """Converte uma linha do cursor em objeto de domínio."""
        return cls(
            id_categoria=row.get("id_categoria"),
            nome_categoria=row.get("nome_categoria") or "",
            descricao=row.get("descricao") or None,
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas e pré-preenchimento de formulários."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
