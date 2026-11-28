"""Modelo da entidade Objeto (espelho da tabela Objeto do schema)."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any

COLUNAS = (
    "id_objeto",
    "id_categoria",
    "titulo",
    "descricao",
    "marca",
    "cor",
    "status",
    "data_cadastro",
)


@dataclass
class Objeto:
    id_objeto: int | None = None
    id_categoria: int | None = None
    titulo: str = ""
    descricao: str | None = None
    marca: str | None = None
    cor: str | None = None
    status: str = "Registrado"
    data_cadastro: datetime | None = None

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "Objeto":
        """Converte uma linha do cursor em objeto de domínio."""
        return cls(
            id_objeto=row.get("id_objeto"),
            id_categoria=row.get("id_categoria"),
            titulo=row.get("titulo") or "",
            descricao=row.get("descricao") or None,
            marca=row.get("marca") or None,
            cor=row.get("cor") or None,
            status=row.get("status") or "Registrado",
            data_cadastro=row.get("data_cadastro"),
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas e formulários."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
