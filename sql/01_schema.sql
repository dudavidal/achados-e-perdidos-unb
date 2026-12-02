SET NAMES utf8mb4;

CREATE TABLE IF NOT EXISTS `Usuario` (
 `id_usuario` INTEGER AUTO_INCREMENT PRIMARY KEY,
 `cpf` VARCHAR(11) UNIQUE,
 `nome` VARCHAR(100) NOT NULL,
 `email` VARCHAR(100) NOT NULL UNIQUE,
 `telefone` VARCHAR(15),
 `tipo_usuario` VARCHAR(30) NOT NULL
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `Local` (
 `id_local` INTEGER AUTO_INCREMENT PRIMARY KEY,
 `campus` VARCHAR(50) NOT NULL,
 `bloco_predio` VARCHAR(100) NOT NULL,
 `ponto_referencia` VARCHAR(150)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `PostoColeta` (
 `id_posto` INTEGER AUTO_INCREMENT PRIMARY KEY,
 `id_local` INTEGER NOT NULL,
 `nome_posto` VARCHAR(100) NOT NULL,
 `horario_funcionamento` VARCHAR(100),
 `telefone` VARCHAR(15),
 CONSTRAINT `fk_posto_local` FOREIGN KEY (`id_local`) REFERENCES `Local`
(`id_local`)
 ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `Funcionario` (
 `id_funcionario` INTEGER AUTO_INCREMENT PRIMARY KEY,
 `id_usuario` INTEGER NOT NULL UNIQUE,
 `id_posto` INTEGER NOT NULL,
 `matricula_servidor` VARCHAR(20) NOT NULL UNIQUE,
 `cargo` VARCHAR(50) NOT NULL,
 CONSTRAINT `fk_func_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `Usuario`
(`id_usuario`)
 ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT `fk_func_posto` FOREIGN KEY (`id_posto`) REFERENCES `PostoColeta`
(`id_posto`)
 ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `Categoria` (
 `id_categoria` INTEGER AUTO_INCREMENT PRIMARY KEY,
 `nome_categoria` VARCHAR(50) NOT NULL UNIQUE,
 `descricao` TEXT
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `Objeto` (
 `id_objeto` INTEGER AUTO_INCREMENT PRIMARY KEY,
 `id_categoria` INTEGER NOT NULL,
 `titulo` VARCHAR(100) NOT NULL,
 `descricao` TEXT,
 `marca` VARCHAR(50),
 `cor` VARCHAR(30),
 `status` VARCHAR(30) NOT NULL DEFAULT 'Registrado',
 `data_cadastro` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT `fk_obj_categoria` FOREIGN KEY (`id_categoria`) REFERENCES
`Categoria` (`id_categoria`)
 ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `RegistroEncontro` (
 `id_registro` INTEGER AUTO_INCREMENT PRIMARY KEY,
 `id_objeto` INTEGER NOT NULL UNIQUE,
 `id_usuario_encontrou` INTEGER NULL,
 `id_posto` INTEGER NOT NULL,
 `id_funcionario_recebeu` INTEGER NOT NULL,
 `data_hora_entrega` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 `local_exato_encontrado` VARCHAR(150),
 `status` VARCHAR(30) NOT NULL DEFAULT 'Registrado',
 CONSTRAINT `fk_encontro_obj` FOREIGN KEY (`id_objeto`) REFERENCES `Objeto`
(`id_objeto`)
 ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT `fk_encontro_usuario` FOREIGN KEY (`id_usuario_encontrou`)
REFERENCES `Usuario` (`id_usuario`)
 ON UPDATE CASCADE ON DELETE SET NULL,
 CONSTRAINT `fk_encontro_posto` FOREIGN KEY (`id_posto`) REFERENCES
`PostoColeta` (`id_posto`)
 ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT `fk_encontro_func` FOREIGN KEY (`id_funcionario_recebeu`)
REFERENCES `Funcionario` (`id_funcionario`)
 ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `RegistroPerda` (
 `id_perda` INTEGER AUTO_INCREMENT PRIMARY KEY,
 `id_objeto` INTEGER NOT NULL UNIQUE,
 `id_usuario` INTEGER NOT NULL,
 `id_local` INTEGER NOT NULL,
 `data_perda` TIMESTAMP NOT NULL,
 `descricao` TEXT,
 `data_registro` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 `status` VARCHAR(30) NOT NULL DEFAULT 'Perda em aberto',
 CONSTRAINT `fk_perda_obj` FOREIGN KEY (`id_objeto`) REFERENCES `Objeto`
(`id_objeto`)
 ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT `fk_perda_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `Usuario`
(`id_usuario`)
 ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT `fk_perda_local` FOREIGN KEY (`id_local`) REFERENCES `Local`
(`id_local`)
 ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `Reivindicacao` (
 `id_reivindicacao` INTEGER AUTO_INCREMENT PRIMARY KEY,
 `id_registro` INTEGER NOT NULL,
 `id_usuario_reclamante` INTEGER NOT NULL,
 `id_perda` INTEGER NULL,
 `data_solicitacao` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 `descricao_comprovacao` TEXT NOT NULL,
 `status_analise` VARCHAR(30) NOT NULL DEFAULT 'Pendente',
 CONSTRAINT `fk_reiv_registro` FOREIGN KEY (`id_registro`) REFERENCES
`RegistroEncontro` (`id_registro`)
 ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT `fk_reiv_usuario` FOREIGN KEY (`id_usuario_reclamante`) REFERENCES `Usuario`
(`id_usuario`)
 ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT `fk_reiv_perda` FOREIGN KEY (`id_perda`) REFERENCES `RegistroPerda`
(`id_perda`)
 ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `Atendimento` (
 `id_atendimento` INTEGER AUTO_INCREMENT PRIMARY KEY,
 `id_reivindicacao` INTEGER NOT NULL,
 `id_funcionario` INTEGER NOT NULL,
 `data_atendimento` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 `resultado` VARCHAR(50) NOT NULL,
 `observacao` TEXT,
 CONSTRAINT `fk_atend_reiv` FOREIGN KEY (`id_reivindicacao`) REFERENCES
`Reivindicacao` (`id_reivindicacao`)
 ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT `fk_atend_func` FOREIGN KEY (`id_funcionario`) REFERENCES
`Funcionario` (`id_funcionario`)
 ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `Devolucao` (
 `id_devolucao` INTEGER AUTO_INCREMENT PRIMARY KEY,
 `id_reivindicacao` INTEGER NOT NULL UNIQUE,
 `id_funcionario_responsavel` INTEGER NOT NULL,
 `descricao` TEXT,
 `data_devolucao` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT `fk_dev_reiv` FOREIGN KEY (`id_reivindicacao`) REFERENCES `Reivindicacao`
(`id_reivindicacao`)
 ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT `fk_dev_func` FOREIGN KEY (`id_funcionario_responsavel`) REFERENCES
`Funcionario` (`id_funcionario`)
 ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `Anexo` (
 `id_anexo` INTEGER AUTO_INCREMENT PRIMARY KEY,
 `id_objeto` INTEGER NULL,
 `id_devolucao` INTEGER NULL,
 `nome_arquivo` VARCHAR(100) NOT NULL,
 `tipo_arquivo` VARCHAR(50) NOT NULL,
 `arquivo` LONGBLOB NOT NULL,
 -- Permite vincular a Objeto, Devolucao ou ambos; nunca a nenhum.
 -- MySQL 8 nao permite CHECK em colunas usadas por acoes referenciais de FK.
 -- Por isso as FKs abaixo nao declaram ON UPDATE/ON DELETE: o padrao
 -- (NO ACTION/RESTRICT) continua impedindo alterar ou excluir o pai.
 CONSTRAINT `ck_anexo_destino` CHECK (
 `id_objeto` IS NOT NULL OR `id_devolucao` IS NOT NULL
 ),
 CONSTRAINT `fk_anexo_obj` FOREIGN KEY (`id_objeto`) REFERENCES `Objeto`
(`id_objeto`),
 CONSTRAINT `fk_anexo_dev` FOREIGN KEY (`id_devolucao`) REFERENCES `Devolucao`
(`id_devolucao`)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS `HistoricoStatus` (
 `id_historico` INTEGER AUTO_INCREMENT PRIMARY KEY,
 `id_registro` INTEGER NOT NULL,
 `id_funcionario` INTEGER NULL,
 `status_anterior` VARCHAR(30) NOT NULL,
 `status_novo` VARCHAR(30) NOT NULL,
 `data_alteracao` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT `fk_hist_registro` FOREIGN KEY (`id_registro`) REFERENCES
`RegistroEncontro` (`id_registro`)
 ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT `fk_hist_func` FOREIGN KEY (`id_funcionario`) REFERENCES
`Funcionario` (`id_funcionario`)
 ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;
