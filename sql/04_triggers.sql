SET NAMES utf8mb4;

-- Triggers antigos removidos: a aplicação já grava o status do objeto ao criar o
-- encontro, e o histórico/sincronização ficam a cargo de tr_historico_status_registro.
DROP TRIGGER IF EXISTS `tr_objeto_status_padrao`;
DROP TRIGGER IF EXISTS `tr_registro_encontro_objeto`;

-- Após alterar o status de um registro, cria uma linha no histórico e sincroniza o objeto.
DROP TRIGGER IF EXISTS `tr_historico_status_registro`;
DELIMITER //
CREATE TRIGGER `tr_historico_status_registro`
AFTER UPDATE ON RegistroEncontro
FOR EACH ROW
BEGIN
    IF NOT (NEW.status <=> OLD.status) THEN
        INSERT INTO HistoricoStatus (
            id_registro,
            id_funcionario,
            status_anterior,
            status_novo
        )
        VALUES (
            NEW.id_registro,
            @sipa_id_funcionario,
            OLD.status,
            NEW.status
        );

        SET @sipa_id_funcionario = NULL;

        UPDATE Objeto
        SET status = NEW.status
        WHERE id_objeto = NEW.id_objeto;
    END IF;
END //
DELIMITER ;