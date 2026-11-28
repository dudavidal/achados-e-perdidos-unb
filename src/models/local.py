"""Modelo da entidade Local (espelho da tabela Local do schema)."""

from dataclasses import dataclass
from typing import Any

COLUNAS = ("id_local", "campus", "bloco_predio", "ponto_referencia")


@dataclass
class Local:
    id_local: int | None = None
    campus: str = ""
    bloco_predio: str = ""
    ponto_referencia: str | None = None

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "Local":
        """Converte uma linha do cursor em objeto de domínio."""
        return cls(
            id_local=row.get("id_local"),
            campus=row.get("campus") or "",
            bloco_predio=row.get("bloco_predio") or "",
            ponto_referencia=row.get("ponto_referencia") or None,
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas e pré-preenchimento de formulários."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
