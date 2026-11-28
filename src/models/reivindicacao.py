"""Modelo da entidade Reivindicacao (espelho da tabela Reivindicacao do schema)."""

from dataclasses import dataclass
from typing import Any

COLUNAS = (
    "id_reivindicacao", "id_registro", "id_usuario_reclamante", "id_perda",
    "data_solicitacao", "descricao_comprovacao", "status_analise",
)


@dataclass
class Reivindicacao:
    id_reivindicacao: int | None = None
    id_registro: int | None = None
    id_usuario_reclamante: int | None = None
    id_perda: int | None = None  # opcional
    data_solicitacao: Any = None
    descricao_comprovacao: str = ""
    status_analise: str = "Pendente"
    # Só para exibição: vêm dos JOINs da consulta.
    titulo: str = ""
    nome_reclamante: str = ""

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
            status_analise=row.get("status_analise") or "",
            titulo=row.get("titulo") or "",
            nome_reclamante=row.get("nome") or "",
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
