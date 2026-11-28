"""Consultas exibidas na interface, delegadas ao consulta_repository.

Os títulos abaixo aparecem no seletor de relatórios da página Consultas.
Cada função devolve uma lista de dicionários pronta para st.dataframe/CSV.
"""

from repositories import consulta_repository as repositorio

RELATORIOS = {
    "Q1 - Registros por tabela": repositorio.registros_por_tabela,
    "Q2 - Objetos por categoria e status": repositorio.objetos_por_categoria_status,
    "Q3 - Encontros por campus": repositorio.encontros_por_campus,
    "Q4 - Reivindicações por situação": repositorio.reivindicoes_por_status,
    "Q5 - Objetos devolvidos": repositorio.objetos_devolvidos,
    "Q6 - Entregas anônimas e identificadas": repositorio.entregas,
    "Q7 - Consistência dos relacionamentos": repositorio.consistencia,
    "Q8 - Anexos armazenados": repositorio.anexos_armazenados,
    "Q9 - Tamanho dos arquivos binários": repositorio.tamanho_anexos,
    "Q10 - Objetos com e sem fotografia": repositorio.objetos_com_foto,
}


def tipos_relatorio() -> list[str]:
    """Nomes exibidos no seletor da tela."""
    return list(RELATORIOS)


def relatorio(tipo: str) -> list[dict]:
    """Executa o relatório escolhido. Levanta ValueError se o nome não existe."""
    funcao = RELATORIOS.get(tipo)
    if funcao is None:
        raise ValueError(f"Relatório desconhecido: {tipo}")
    return funcao()
