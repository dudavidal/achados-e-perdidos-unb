-- Corrige caracteres acentuados que foram gravados como '?' na carga inicial.
-- Os valores abaixo foram tomados de sql/05_dados.sql e identificados pela
-- chave primaria de cada linha. O WHERE inclui o valor corrompido para nao
-- sobrescrever linhas que ja estejam corretas.
-- O banco e as tabelas ja usam utf8mb4; ALTER ... CONVERT nao recuperaria
-- o caractere perdido, por isso a correcao e feita com UPDATE pontual.
SET NAMES utf8mb4;

START TRANSACTION;

-- 1. Usuario.tipo_usuario: 4 funcionarios.
UPDATE `Usuario`
   SET `tipo_usuario` = 'Funcionário'
 WHERE `id_usuario` IN (7, 8, 9, 10)
   AND `tipo_usuario` = 'Funcion?rio';

-- 2. Categoria.nome_categoria: garrafas termicas.
UPDATE `Categoria`
   SET `nome_categoria` = 'Garrafas térmicas'
 WHERE `id_categoria` = 7
   AND `nome_categoria` = 'Garrafas t?rmicas';

-- 3. Objeto.titulo: 5 objetos.
UPDATE `Objeto`
   SET `titulo` = 'Garrafa térmica azul'
 WHERE `id_objeto` = 4
   AND `titulo` = 'Garrafa t?rmica azul';

UPDATE `Objeto`
   SET `titulo` = 'Óculos de grau'
 WHERE `id_objeto` = 6
   AND `titulo` = '?culos de grau';

UPDATE `Objeto`
   SET `titulo` = 'Calculadora científica'
 WHERE `id_objeto` = 8
   AND `titulo` = 'Calculadora cient?fica';

UPDATE `Objeto`
   SET `titulo` = 'Relógio de pulso'
 WHERE `id_objeto` = 14
   AND `titulo` = 'Rel?gio de pulso';

UPDATE `Objeto`
   SET `titulo` = 'Livro de programação'
 WHERE `id_objeto` = 15
   AND `titulo` = 'Livro de programa??o';

-- 4. Objeto.status: objetos 9 e 10 em devolucao.
UPDATE `Objeto`
   SET `status` = 'Em devolução'
 WHERE `id_objeto` IN (9, 10)
   AND `status` = 'Em devolu??o';

-- 5. RegistroEncontro.status: registros 9 e 10.
UPDATE `RegistroEncontro`
   SET `status` = 'Em devolução'
 WHERE `id_registro` IN (9, 10)
   AND `status` = 'Em devolu??o';

-- 6. RegistroPerda.status: perdas 9 e 10.
UPDATE `RegistroPerda`
   SET `status` = 'Em devolução'
 WHERE `id_perda` IN (9, 10)
   AND `status` = 'Em devolu??o';

-- 7. HistoricoStatus.status_anterior: 8 mudancas.
UPDATE `HistoricoStatus`
   SET `status_anterior` = 'Em devolução'
 WHERE `id_historico` IN (3, 6, 9, 12, 15, 18, 21, 24)
   AND `status_anterior` = 'Em devolu??o';

-- 8. HistoricoStatus.status_novo: 10 mudancas.
UPDATE `HistoricoStatus`
   SET `status_novo` = 'Em devolução'
 WHERE `id_historico` IN (2, 5, 8, 11, 14, 17, 20, 23, 26, 28)
   AND `status_novo` = 'Em devolu??o';

COMMIT;

-- =====================================================================
-- Validacao
-- =====================================================================

-- V1. Todas as colunas corrigidas devem retornar 0 pendencias.
SELECT 'Usuario.tipo_usuario' AS coluna, COUNT(*) AS pendentes FROM `Usuario` WHERE `tipo_usuario` LIKE '%?%'
UNION ALL SELECT 'Categoria.nome_categoria', COUNT(*) FROM `Categoria` WHERE `nome_categoria` LIKE '%?%'
UNION ALL SELECT 'Objeto.titulo', COUNT(*) FROM `Objeto` WHERE `titulo` LIKE '%?%'
UNION ALL SELECT 'Objeto.status', COUNT(*) FROM `Objeto` WHERE `status` LIKE '%?%'
UNION ALL SELECT 'RegistroEncontro.status', COUNT(*) FROM `RegistroEncontro` WHERE `status` LIKE '%?%'
UNION ALL SELECT 'RegistroPerda.status', COUNT(*) FROM `RegistroPerda` WHERE `status` LIKE '%?%'
UNION ALL SELECT 'HistoricoStatus.status_anterior', COUNT(*) FROM `HistoricoStatus` WHERE `status_anterior` LIKE '%?%'
UNION ALL SELECT 'HistoricoStatus.status_novo', COUNT(*) FROM `HistoricoStatus` WHERE `status_novo` LIKE '%?%';

-- V2. Valores finais das chaves corrigidas.
SELECT `id_usuario`, `tipo_usuario` FROM `Usuario` WHERE `id_usuario` IN (7, 8, 9, 10) ORDER BY `id_usuario`;
SELECT `id_categoria`, `nome_categoria` FROM `Categoria` WHERE `id_categoria` = 7;
SELECT `id_objeto`, `titulo`, `status` FROM `Objeto` WHERE `id_objeto` IN (4, 6, 8, 9, 10, 14, 15) ORDER BY `id_objeto`;
SELECT `id_registro`, `status` FROM `RegistroEncontro` WHERE `id_registro` IN (9, 10) ORDER BY `id_registro`;
SELECT `id_perda`, `status` FROM `RegistroPerda` WHERE `id_perda` IN (9, 10) ORDER BY `id_perda`;
SELECT `id_historico`, `status_anterior`, `status_novo`
  FROM `HistoricoStatus`
 WHERE `id_historico` IN (2, 3, 5, 6, 8, 9, 11, 12, 14, 15, 17, 18, 20, 21, 23, 24, 26, 28)
 ORDER BY `id_historico`;

-- V3. Conferencia da conexao/codificacao usada pelo script.
SELECT @@character_set_connection AS charset_conexao, @@collation_connection AS collation_conexao;
SELECT SCHEMA_NAME, DEFAULT_CHARACTER_SET_NAME, DEFAULT_COLLATION_NAME
  FROM information_schema.SCHEMATA
 WHERE SCHEMA_NAME = DATABASE();
