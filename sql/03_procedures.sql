SET NAMES utf8mb4;

DELIMITER //

-- Altera o status de um registro de encontro e registra o funcionário responsável pela mudança.
DROP PROCEDURE IF EXISTS `sp_alterar_status_registro` //
CREATE PROCEDURE `sp_alterar_status_registro`(
    IN p_id_registro INTEGER,
    IN p_status_novo VARCHAR(30),
    IN p_id_funcionario INTEGER
)
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM RegistroEncontro
        WHERE id_registro = p_id_registro
    ) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Registro de encontro não encontrado.';
    END IF;

    SET @sipa_id_funcionario = p_id_funcionario;

    UPDATE RegistroEncontro
    SET
        status = p_status_novo
    WHERE id_registro = p_id_registro;
END //

DELIMITER ;