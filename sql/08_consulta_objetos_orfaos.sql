-- Somente leitura: identifica objetos sem RegistroEncontro e sem RegistroPerda.
-- Um objeto órfão é aquele que não entrou no sistema por um dos dois registros.
-- Este arquivo não altera dados.

-- 1) Todos os órfãos, com as dependências que ainda podem existir.
SELECT
    o.`id_objeto`,
    o.`titulo`,
    o.`status`,
    o.`data_cadastro`,
    (SELECT COUNT(*) FROM `RegistroEncontro` e
       WHERE e.`id_objeto` = o.`id_objeto`) AS `encontros`,
    (SELECT COUNT(*) FROM `RegistroPerda` p
       WHERE p.`id_objeto` = o.`id_objeto`) AS `perdas`,
    (SELECT COUNT(*) FROM `Anexo` a
       WHERE a.`id_objeto` = o.`id_objeto`) AS `anexos_do_objeto`,
    (SELECT COUNT(*) FROM `Anexo` a
       WHERE a.`id_objeto` = o.`id_objeto`
         AND a.`id_devolucao` IS NOT NULL) AS `comprovantes_de_devolucao`,
    (SELECT COUNT(*) FROM `Reivindicacao` r
       WHERE r.`id_registro` IN (
             SELECT `id_registro` FROM `RegistroEncontro`
              WHERE `id_objeto` = o.`id_objeto`)
          OR r.`id_perda` IN (
             SELECT `id_perda` FROM `RegistroPerda`
              WHERE `id_objeto` = o.`id_objeto`)) AS `reivindicacoes`
FROM `Objeto` o
WHERE NOT EXISTS (
          SELECT 1 FROM `RegistroEncontro` e
           WHERE e.`id_objeto` = o.`id_objeto`)
  AND NOT EXISTS (
          SELECT 1 FROM `RegistroPerda` p
           WHERE p.`id_objeto` = o.`id_objeto`)
ORDER BY o.`id_objeto`;

-- 2) Conferência dos órfãos antigos citados na auditoria (24-30, 32 e 85).
--    Esperado: encontros = 0, perdas = 0, comprovantes = 0, reivindicacoes = 0.
--    O objeto 85 possui 1 anexo do próprio objeto (foto), sem vínculo com devolução.
SELECT
    o.`id_objeto`,
    o.`titulo`,
    o.`status`,
    o.`data_cadastro`,
    (SELECT COUNT(*) FROM `Anexo` a
       WHERE a.`id_objeto` = o.`id_objeto`) AS `anexos_do_objeto`
FROM `Objeto` o
WHERE o.`id_objeto` IN (24, 25, 26, 27, 28, 29, 30, 32, 85)
ORDER BY o.`id_objeto`;
