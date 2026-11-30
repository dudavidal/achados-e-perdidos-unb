SET NAMES utf8mb4;

-- Exibe os objetos encontrados com seus dados principais e a identificação do posto de coleta.
CREATE OR REPLACE VIEW `vw_objetos_encontrados` AS
SELECT
    o.id_objeto,
    o.titulo,
    o.marca,
    o.cor,
    o.status,
    c.nome_categoria,
    re.local_exato_encontrado,
    re.data_hora_entrega,
    pc.nome_posto
FROM Objeto AS o
JOIN Categoria AS c ON c.id_categoria = o.id_categoria
JOIN RegistroEncontro AS re ON re.id_objeto = o.id_objeto
JOIN PostoColeta AS pc ON pc.id_posto = re.id_posto
WHERE o.status = 'Encontrado';

-- Lista as reivindicações pendentes com o nome do reclamante e o objeto solicitado.
CREATE OR REPLACE VIEW `vw_reivindicacoes_pendentes` AS
SELECT
    r.id_reivindicacao,
    r.data_solicitacao,
    r.descricao_comprovacao,
    u.nome AS nome_reclamante,
    o.titulo AS objeto
FROM Reivindicacao AS r
JOIN Usuario AS u ON u.id_usuario = r.id_usuario_reclamante
JOIN RegistroEncontro AS re ON re.id_registro = r.id_registro
JOIN Objeto AS o ON o.id_objeto = re.id_objeto
WHERE r.status_analise = 'Pendente';

-- Resume a quantidade de objetos cadastrados em cada categoria.
CREATE OR REPLACE VIEW `vw_resumo_objetos_por_categoria` AS
SELECT
    c.id_categoria,
    c.nome_categoria,
    COUNT(o.id_objeto) AS quantidade_objetos
FROM Categoria AS c
LEFT JOIN Objeto AS o ON o.id_categoria = c.id_categoria
GROUP BY c.id_categoria, c.nome_categoria;