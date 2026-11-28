"""Modelo da entidade RegistroEncontro (espelho da tabela RegistroEncontro)."""

from dataclasses import dataclass
from typing import Any

COLUNAS = (
    "id_registro", "id_objeto", "id_usuario_encontrou", "id_posto",
    "id_funcionario_recebeu", "data_hora_entrega", "local_exato_encontrado", "status",
)


@dataclass
class RegistroEncontro:
    id_registro: int | None = None
    id_objeto: int | None = None
    id_usuario_encontrou: int | None = None  # NULL = entrega anônima
    id_posto: int | None = None
    id_funcionario_recebeu: int | None = None
    data_hora_entrega: Any = None
    local_exato_encontrado: str | None = None
    status: str = "Registrado"
    # Só para exibição: vêm dos JOINs da consulta.
    titulo: str = ""
    nome_posto: str = ""
    nome_encontrou: str = ""
    nome_recebeu: str = ""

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
            status=row.get("status") or "",
            titulo=row.get("titulo") or "",
            nome_posto=row.get("nome_posto") or "",
            nome_encontrou=row.get("nome_encontrou") or "",
            nome_recebeu=row.get("nome_recebeu") or "",
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
