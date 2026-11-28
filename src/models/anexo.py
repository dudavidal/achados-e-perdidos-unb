"""Modelo da entidade Anexo (espelho da tabela Anexo do schema)."""

from dataclasses import dataclass
from typing import Any

COLUNAS = (
    "id_anexo",
    "id_objeto",
    "id_devolucao",
    "nome_arquivo",
    "tipo_arquivo",
    "arquivo",
)


@dataclass
class Anexo:
    id_anexo: int | None = None
    id_objeto: int | None = None
    id_devolucao: int | None = None
    nome_arquivo: str = ""
    tipo_arquivo: str = ""
    arquivo: bytes = b""

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "Anexo":
        """Converte uma linha do cursor; LONGBLOB vira bytes."""
        return cls(
            id_anexo=row.get("id_anexo"),
            id_objeto=row.get("id_objeto"),
            id_devolucao=row.get("id_devolucao"),
            nome_arquivo=row.get("nome_arquivo") or "",
            tipo_arquivo=row.get("tipo_arquivo") or "",
            arquivo=bytes(row.get("arquivo") or b""),
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana; o blob continua em bytes."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
