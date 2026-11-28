"""Modelo da entidade RegistroPerda (espelho da tabela RegistroPerda do schema)."""

from dataclasses import dataclass
from typing import Any

COLUNAS = (
    "id_perda", "id_objeto", "id_usuario", "id_local", "data_perda",
    "descricao", "data_registro", "status",
)


@dataclass
class RegistroPerda:
    id_perda: int | None = None
    id_objeto: int | None = None
    id_usuario: int | None = None
    id_local: int | None = None
    data_perda: Any = None
    descricao: str | None = None
    data_registro: Any = None
    status: str = "Ativo"
    # Só para exibição: vêm dos JOINs da consulta.
    titulo: str = ""
    local_descricao: str = ""
    nome_usuario: str = ""

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "RegistroPerda":
        """Converte uma linha do cursor em objeto de domínio."""
        campus = row.get("campus") or ""
        return cls(
            id_perda=row.get("id_perda"),
            id_objeto=row.get("id_objeto"),
            id_usuario=row.get("id_usuario"),
            id_local=row.get("id_local"),
            data_perda=row.get("data_perda"),
            descricao=row.get("descricao") or None,
            data_registro=row.get("data_registro"),
            status=row.get("status") or "",
            titulo=row.get("titulo") or "",
            local_descricao=f"{campus} · {row.get('bloco_predio') or ''}" if campus else "",
            nome_usuario=row.get("nome") or "",
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
