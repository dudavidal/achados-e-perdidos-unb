"""Modelo da entidade PostoColeta (espelho da tabela PostoColeta do schema)."""

from dataclasses import dataclass
from typing import Any

COLUNAS = ("id_posto", "id_local", "nome_posto", "horario_funcionamento", "telefone")


@dataclass
class PostoColeta:
    id_posto: int | None = None
    id_local: int | None = None
    nome_posto: str = ""
    horario_funcionamento: str | None = None
    telefone: str | None = None
    # Só para exibição: vem do JOIN com Local na consulta, não é salvo na tabela.
    local_descricao: str = ""

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "PostoColeta":
        """Converte uma linha do cursor em objeto de domínio."""
        campus = row.get("campus") or ""
        bloco = row.get("bloco_predio") or ""
        return cls(
            id_posto=row.get("id_posto"),
            id_local=row.get("id_local"),
            nome_posto=row.get("nome_posto") or "",
            horario_funcionamento=row.get("horario_funcionamento") or None,
            telefone=row.get("telefone") or None,
            local_descricao=f"{campus} · {bloco}" if campus else "",
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas e pré-preenchimento de formulários."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
