-- Limpeza segura dos objetos órfãos antigos (24-30, 32 e 85).
-- NAO executar automaticamente: rode antes a consulta 08_consulta_objetos_orfaos.sql
-- e confirme que, para cada ID, encontros = 0, perdas = 0,
-- comprovantes_de_devolucao = 0 e reivindicacoes = 0.
-- O objeto 85 tem uma foto em Anexo; ela é removida junto, pois não é
-- comprovante de devolução. Os demais IDs não possuem anexos.
--
-- Esta limpeza é mantida à parte da aplicação: nenhum código remove esses dados.

START TRANSACTION;

DELETE FROM `Anexo`
WHERE `id_objeto` IN (24, 25, 26, 27, 28, 29, 30, 32, 85)
  AND `id_devolucao` IS NULL;

DELETE FROM `Objeto`
WHERE `id_objeto` IN (24, 25, 26, 27, 28, 29, 30, 32, 85)
  AND NOT EXISTS (
      SELECT 1 FROM `RegistroEncontro` e WHERE e.`id_objeto` = `Objeto`.`id_objeto`)
  AND NOT EXISTS (
      SELECT 1 FROM `RegistroPerda` p WHERE p.`id_objeto` = `Objeto`.`id_objeto`);

-- Confira o resultado antes de confirmar. Se algo inesperado aparecer,
-- use ROLLBACK; em vez de COMMIT.
SELECT ROW_COUNT() AS `objetos_removidos`;

COMMIT;
-- ROLLBACK;
