"""Modelo da entidade Devolucao (espelho da tabela Devolucao do schema)."""

from dataclasses import dataclass
from typing import Any

COLUNAS = (
    "id_devolucao", "id_reivindicacao", "id_funcionario_responsavel",
    "descricao", "data_devolucao",
)


@dataclass
class Devolucao:
    id_devolucao: int | None = None
    id_reivindicacao: int | None = None
    id_funcionario_responsavel: int | None = None
    descricao: str | None = None
    data_devolucao: Any = None
    # Só para exibição: vem do JOIN Funcionario → Usuario.
    nome_responsavel: str = ""

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "Devolucao":
        """Converte uma linha do cursor em objeto de domínio."""
        return cls(
            id_devolucao=row.get("id_devolucao"),
            id_reivindicacao=row.get("id_reivindicacao"),
            id_funcionario_responsavel=row.get("id_funcionario_responsavel"),
            descricao=row.get("descricao") or None,
            data_devolucao=row.get("data_devolucao"),
            nome_responsavel=row.get("nome") or "",
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
