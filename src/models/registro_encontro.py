"""Modelo de RegistroEncontro (espelho da tabela RegistroEncontro)."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any

COLUNAS = (
    "id_registro",
    "id_objeto",
    "id_usuario_encontrou",
    "id_posto",
    "id_funcionario_recebeu",
    "data_hora_entrega",
    "local_exato_encontrado",
    "status",
)


@dataclass
class RegistroEncontro:
    id_registro: int | None = None
    id_objeto: int | None = None
    id_usuario_encontrou: int | None = None
    id_posto: int | None = None
    id_funcionario_recebeu: int | None = None
    data_hora_entrega: datetime | None = None
    local_exato_encontrado: str | None = None
    status: str = "Registrado"

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "RegistroEncontro":
        """Converte uma linha do cursor em objeto de domínio."""
        return cls(
            id_registro=row.get("id_registro"),
            id_objeto=row.get("id_objeto"),
            id_usuario_encontrou=row.get("id_usuario_encontrou"),
            id_posto=row.get("id_posto"),
            id_funcionario_recebeu=row.get("id_funcionario_recebeu"),
            data_hora_entrega=row.get("data_hora_entrega"),
            local_exato_encontrado=row.get("local_exato_encontrado") or None,
            status=row.get("status") or "Registrado",
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas e formulários."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
