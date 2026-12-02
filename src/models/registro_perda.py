"""Modelo de RegistroPerda (espelho da tabela RegistroPerda)."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any

COLUNAS = (
    "id_perda",
    "id_objeto",
    "id_usuario",
    "id_local",
    "data_perda",
    "descricao",
    "data_registro",
    "status",
)


@dataclass
class RegistroPerda:
    id_perda: int | None = None
    id_objeto: int | None = None
    id_usuario: int | None = None
    id_local: int | None = None
    data_perda: datetime | None = None
    descricao: str | None = None
    data_registro: datetime | None = None
    status: str = "Perda em aberto"

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "RegistroPerda":
        """Converte uma linha do cursor em objeto de domínio."""
        return cls(
            id_perda=row.get("id_perda"),
            id_objeto=row.get("id_objeto"),
            id_usuario=row.get("id_usuario"),
            id_local=row.get("id_local"),
            data_perda=row.get("data_perda"),
            descricao=row.get("descricao") or None,
            data_registro=row.get("data_registro"),
            status=row.get("status") or "Perda em aberto",
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas e formulários."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
