"""Modelo de Reivindicacao (espelho da tabela Reivindicacao)."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any

COLUNAS = (
    "id_reivindicacao",
    "id_registro",
    "id_usuario_reclamante",
    "id_perda",
    "data_solicitacao",
    "descricao_comprovacao",
    "status_analise",
)


@dataclass
class Reivindicacao:
    id_reivindicacao: int | None = None
    id_registro: int | None = None
    id_usuario_reclamante: int | None = None
    id_perda: int | None = None
    data_solicitacao: datetime | None = None
    descricao_comprovacao: str = ""
    status_analise: str = "Pendente"

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "Reivindicacao":
        """Converte uma linha do cursor em objeto de domínio."""
        return cls(
            id_reivindicacao=row.get("id_reivindicacao"),
            id_registro=row.get("id_registro"),
            id_usuario_reclamante=row.get("id_usuario_reclamante"),
            id_perda=row.get("id_perda"),
            data_solicitacao=row.get("data_solicitacao"),
            descricao_comprovacao=row.get("descricao_comprovacao") or "",
            status_analise=row.get("status_analise") or "Pendente",
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas e formulários."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
