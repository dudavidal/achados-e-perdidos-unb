"""Modelo da entidade Objeto (espelho da tabela Objeto do schema)."""

from dataclasses import dataclass
from typing import Any

COLUNAS = (
    "id_objeto", "id_categoria", "titulo", "descricao", "marca", "cor",
    "status", "data_cadastro",
)


@dataclass
class Objeto:
    id_objeto: int | None = None
    id_categoria: int | None = None
    titulo: str = ""
    descricao: str | None = None
    marca: str | None = None
    cor: str | None = None
    status: str = "Registrado"
    data_cadastro: Any = None
    # Só para exibição: vêm do JOIN com Categoria e da contagem de Anexo.
    nome_categoria: str = ""
    qtd_fotos: int = 0

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "Objeto":
        """Converte uma linha do cursor em objeto de domínio."""
        return cls(
            id_objeto=row.get("id_objeto"),
            id_categoria=row.get("id_categoria"),
            titulo=row.get("titulo") or "",
            descricao=row.get("descricao") or None,
            marca=row.get("marca") or None,
            cor=row.get("cor") or None,
            status=row.get("status") or "",
            data_cadastro=row.get("data_cadastro"),
            nome_categoria=row.get("nome_categoria") or "",
            qtd_fotos=row.get("qtd_fotos") or 0,
        )

    def to_dict(self) -> dict[str, Any]:
        """Representação plana para tabelas e pré-preenchimento de formulários."""
        return {coluna: getattr(self, coluna) for coluna in COLUNAS}
