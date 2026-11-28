"""Modelo da entidade Atendimento (espelho da tabela Atendimento do schema).

Um atendimento é gerado quando um funcionário aprova ou recusa uma reivindicação.
"""

from dataclasses import dataclass
from typing import Any

COLUNAS = (
    "id_atendimento", "id_reivindicacao", "id_funcionario",
    "data_atendimento", "resultado", "observacao",
)


@dataclass
class Atendimento:
    id_atendimento: int | None = None
    id_reivindicacao: int | None = None
    id_funcionario: int | None = None
    data_atendimento: Any = None
    resultado: str = ""
    observacao: str | None = None

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "Atendimento":
        """Converte uma linha do cursor em objeto de domínio."""
        return cls(
            id_atendimento=row.get("id_atendimento"),
            id_reivindicacao=row.get("id_reivindicacao"),
            id_funcionario=row.get("id_funcionario"),
            data_atendimento=row.get("data_atendimento"),
            resultado=row.get("resultado") or "",
            observacao=row.get("observacao") or None,
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
