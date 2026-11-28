"""Modelo da entidade Anexo (espelho da tabela Anexo do schema).

O campo `arquivo` guarda os bytes do arquivo (coluna LONGBLOB): é o dado binário
pedido na especificação.
"""

from dataclasses import dataclass
from typing import Any

COLUNAS = ("id_anexo", "id_objeto", "id_devolucao", "nome_arquivo", "tipo_arquivo")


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
        """Converte uma linha do cursor em objeto de domínio."""
        return cls(
            id_anexo=row.get("id_anexo"),
            id_objeto=row.get("id_objeto"),
            id_devolucao=row.get("id_devolucao"),
            nome_arquivo=row.get("nome_arquivo") or "",
            tipo_arquivo=row.get("tipo_arquivo") or "",
            arquivo=row.get("arquivo") or b"",
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana (sem os bytes do arquivo)."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
