-- Recria o banco do zero, na ordem exigida pelos objetos do projeto.
--
-- Execute a partir da pasta raiz do projeto:
--   mysql -u root -p --default-character-set=utf8mb4 < sql/00_recriar_banco.sql
-- ou, dentro do cliente MySQL:
--   SOURCE sql/00_recriar_banco.sql;
--
-- No Docker, com a pasta copiada para /sql e o diretório atual em /:
--   SOURCE /sql/00_recriar_banco.sql;
--
-- Depois de recriar o banco, rode novamente as imagens:
--   python sql/06_inserir_anexos.py

SET NAMES utf8mb4;

DROP DATABASE IF EXISTS achados_e_perdidos;
CREATE DATABASE achados_e_perdidos
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE achados_e_perdidos;

-- 1. Tabelas.
SOURCE sql/01_schema.sql;

-- 2. Triggers antes dos dados: o trigger de RegistroEncontro sincroniza o
--    status dos objetos 16 a 20, que no arquivo de dados aparecem como
--    'Registrado' mas possuem encontro com status 'Encontrado'.
SOURCE sql/04_triggers.sql;

-- 3. Dados de teste (com as tabelas vazias).
SOURCE sql/05_dados.sql;

-- 4. Views.
SOURCE sql/02_views.sql;

-- 5. Procedures (a de reivindicações pendentes depende da view criada acima).
SOURCE sql/03_procedures.sql;

SELECT 'Banco achados_e_perdidos recriado com sucesso.' AS resultado;
