"""Consultas de verificação Q1–Q10 (mesmas SQL de sql/05_dados.sql).

Ficam num repositório à parte para que a interface possa exibir os resultados
sem duplicar SQL. Nenhuma função altera dados.
"""

from decimal import Decimal

from database import conexao


def _valor_simples(valor):
    """Converte Decimal do MySQL em número comum para tabela e CSV."""
    if isinstance(valor, Decimal):
        return int(valor) if valor == valor.to_integral_value() else float(valor)
    return valor


def executar(sql: str, parametros: tuple = ()) -> list[dict]:
    """Executa uma consulta de leitura e devolve linhas como dicionário."""
    with conexao.conectar() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, parametros)
            return [
                {chave: _valor_simples(valor) for chave, valor in linha.items()}
                for linha in cursor.fetchall()
            ]
        finally:
            cursor.close()


def registros_por_tabela() -> list[dict]:
    """Q1. Quantidade de registros por tabela."""
    return executar(
        "SELECT 'Usuario' AS tabela, COUNT(*) AS registros FROM Usuario "
        "UNION ALL SELECT 'Local', COUNT(*) FROM Local "
        "UNION ALL SELECT 'PostoColeta', COUNT(*) FROM PostoColeta "
        "UNION ALL SELECT 'Funcionario', COUNT(*) FROM Funcionario "
        "UNION ALL SELECT 'Categoria', COUNT(*) FROM Categoria "
        "UNION ALL SELECT 'Objeto', COUNT(*) FROM Objeto "
        "UNION ALL SELECT 'RegistroEncontro', COUNT(*) FROM RegistroEncontro "
        "UNION ALL SELECT 'RegistroPerda', COUNT(*) FROM RegistroPerda "
        "UNION ALL SELECT 'Reivindicacao', COUNT(*) FROM Reivindicacao "
        "UNION ALL SELECT 'Atendimento', COUNT(*) FROM Atendimento "
        "UNION ALL SELECT 'Devolucao', COUNT(*) FROM Devolucao "
        "UNION ALL SELECT 'Anexo', COUNT(*) FROM Anexo "
        "UNION ALL SELECT 'HistoricoStatus', COUNT(*) FROM HistoricoStatus "
        "ORDER BY tabela"
    )


def objetos_por_categoria_status() -> list[dict]:
    """Q2. Objetos por categoria e status."""
    return executar(
        "SELECT c.nome_categoria AS categoria, o.status AS status, "
        "COUNT(*) AS objetos FROM Objeto o "
        "JOIN Categoria c ON c.id_categoria = o.id_categoria "
        "GROUP BY c.nome_categoria, o.status "
        "ORDER BY c.nome_categoria, o.status"
    )


def encontros_por_campus() -> list[dict]:
    """Q3. Registros de encontro por campus."""
    return executar(
        "SELECT l.campus AS campus, COUNT(*) AS encontros, "
        "SUM(CASE WHEN e.id_usuario_encontrou IS NULL THEN 1 ELSE 0 END) AS anonimos, "
        "SUM(CASE WHEN e.id_usuario_encontrou IS NOT NULL THEN 1 ELSE 0 END) "
        "AS identificados "
        "FROM RegistroEncontro e "
        "JOIN PostoColeta p ON p.id_posto = e.id_posto "
        "JOIN Local l ON l.id_local = p.id_local "
        "GROUP BY l.campus ORDER BY l.campus"
    )


def reivindicoes_por_status() -> list[dict]:
    """Q4. Reivindicações por situação."""
    return executar(
        "SELECT status_analise AS status, COUNT(*) AS reivindicacoes "
        "FROM Reivindicacao GROUP BY status_analise ORDER BY status_analise"
    )


def objetos_devolvidos() -> list[dict]:
    """Q5. Objetos devolvidos (encontro -> reivindicação -> devolução)."""
    return executar(
        "SELECT o.id_objeto AS id_objeto, o.titulo AS titulo, "
        "d.id_devolucao AS id_devolucao, d.data_devolucao AS data_devolucao "
        "FROM Devolucao d "
        "JOIN Reivindicacao r ON r.id_reivindicacao = d.id_reivindicacao "
        "JOIN RegistroEncontro e ON e.id_registro = r.id_registro "
        "JOIN Objeto o ON o.id_objeto = e.id_objeto "
        "ORDER BY d.data_devolucao"
    )


def entregas() -> list[dict]:
    """Q6. Entregas anônimas e identificadas."""
    return executar(
        "SELECT CASE WHEN id_usuario_encontrou IS NULL THEN 'Anonima' "
        "ELSE 'Identificada' END AS tipo_entrega, COUNT(*) AS entregas "
        "FROM RegistroEncontro GROUP BY tipo_entrega"
    )


def consistencia() -> list[dict]:
    """Q7. Consistência dos relacionamentos (todos os valores devem ser 0)."""
    return executar(
        "SELECT 'Posto sem local' AS verificacao, COUNT(*) AS problemas "
        "FROM PostoColeta p LEFT JOIN Local l ON l.id_local = p.id_local "
        "WHERE l.id_local IS NULL "
        "UNION ALL SELECT 'Funcionario sem usuario', COUNT(*) "
        "FROM Funcionario f LEFT JOIN Usuario u ON u.id_usuario = f.id_usuario "
        "WHERE u.id_usuario IS NULL "
        "UNION ALL SELECT 'Objeto sem categoria', COUNT(*) "
        "FROM Objeto o LEFT JOIN Categoria c ON c.id_categoria = o.id_categoria "
        "WHERE c.id_categoria IS NULL "
        "UNION ALL SELECT 'Encontro sem objeto', COUNT(*) "
        "FROM RegistroEncontro e LEFT JOIN Objeto o ON o.id_objeto = e.id_objeto "
        "WHERE o.id_objeto IS NULL "
        "UNION ALL SELECT 'Perda sem objeto', COUNT(*) "
        "FROM RegistroPerda p LEFT JOIN Objeto o ON o.id_objeto = p.id_objeto "
        "WHERE o.id_objeto IS NULL "
        "UNION ALL SELECT 'Reivindicacao sem encontro', COUNT(*) "
        "FROM Reivindicacao r LEFT JOIN RegistroEncontro e ON e.id_registro = r.id_registro "
        "WHERE e.id_registro IS NULL "
        "UNION ALL SELECT 'Atendimento sem reivindicacao', COUNT(*) "
        "FROM Atendimento a LEFT JOIN Reivindicacao r "
        "ON r.id_reivindicacao = a.id_reivindicacao WHERE r.id_reivindicacao IS NULL "
        "UNION ALL SELECT 'Devolucao sem reivindicacao', COUNT(*) "
        "FROM Devolucao d LEFT JOIN Reivindicacao r "
        "ON r.id_reivindicacao = d.id_reivindicacao WHERE r.id_reivindicacao IS NULL "
        "UNION ALL SELECT 'Historico sem encontro', COUNT(*) "
        "FROM HistoricoStatus h LEFT JOIN RegistroEncontro e ON e.id_registro = h.id_registro "
        "WHERE e.id_registro IS NULL "
        "UNION ALL SELECT 'Devolucao sem aprovacao', COUNT(*) "
        "FROM Devolucao d JOIN Reivindicacao r ON r.id_reivindicacao = d.id_reivindicacao "
        "WHERE r.status_analise <> 'Aprovada' "
        "UNION ALL SELECT 'Anexo sem destino', COUNT(*) "
        "FROM Anexo a WHERE a.id_objeto IS NULL AND a.id_devolucao IS NULL"
    )


def anexos_armazenados() -> list[dict]:
    """Q8. Quantidade de anexos armazenados."""
    return executar(
        "SELECT COUNT(*) AS anexos_armazenados, "
        "SUM(CASE WHEN arquivo IS NOT NULL THEN 1 ELSE 0 END) AS com_conteudo_binario "
        "FROM Anexo"
    )


def tamanho_anexos() -> list[dict]:
    """Q9. Tamanho em bytes dos arquivos binários inseridos."""
    return executar(
        "SELECT COALESCE(SUM(OCTET_LENGTH(arquivo)), 0) AS total_bytes, "
        "COALESCE(MIN(OCTET_LENGTH(arquivo)), 0) AS menor_arquivo_bytes, "
        "COALESCE(MAX(OCTET_LENGTH(arquivo)), 0) AS maior_arquivo_bytes FROM Anexo"
    )


def objetos_com_foto() -> list[dict]:
    """Q10. Objetos com e sem fotografia."""
    return executar(
        "SELECT CASE WHEN a.id_anexo IS NULL THEN 'Sem fotografia' "
        "ELSE 'Com fotografia' END AS situacao, "
        "COUNT(DISTINCT o.id_objeto) AS objetos FROM Objeto o "
        "LEFT JOIN Anexo a ON a.id_objeto = o.id_objeto GROUP BY situacao"
    )
