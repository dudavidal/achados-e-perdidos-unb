"""Modelo de HistoricoStatus (espelho da tabela HistoricoStatus)."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any

COLUNAS = (
    "id_historico",
    "id_registro",
    "id_funcionario",
    "status_anterior",
    "status_novo",
    "data_alteracao",
)


@dataclass
class HistoricoStatus:
    id_historico: int | None = None
    id_registro: int | None = None
    id_funcionario: int | None = None
    status_anterior: str = ""
    status_novo: str = ""
    data_alteracao: datetime | None = None

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "HistoricoStatus":
        """Converte uma linha do cursor em objeto de domínio."""
        return cls(
            id_historico=row.get("id_historico"),
            id_registro=row.get("id_registro"),
            id_funcionario=row.get("id_funcionario"),
            status_anterior=row.get("status_anterior") or "",
            status_novo=row.get("status_novo") or "",
            data_alteracao=row.get("data_alteracao"),
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas e formulários."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
