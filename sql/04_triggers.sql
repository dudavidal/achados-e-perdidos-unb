SET NAMES utf8mb4;

-- Antes de inserir um objeto, atribui o status padrão caso nenhum status tenha sido informado.
DROP TRIGGER IF EXISTS `tr_objeto_status_padrao`;
DELIMITER //
CREATE TRIGGER `tr_objeto_status_padrao`
BEFORE INSERT ON Objeto
FOR EACH ROW
BEGIN
    IF NEW.status IS NULL OR TRIM(NEW.status) = '' THEN
        SET NEW.status = 'Registrado';
    END IF;
END //
DELIMITER ;

-- Após inserir um registro de encontro, atualiza o status do objeto relacionado.
DROP TRIGGER IF EXISTS `tr_registro_encontro_objeto`;
DELIMITER //
CREATE TRIGGER `tr_registro_encontro_objeto`
AFTER INSERT ON RegistroEncontro
FOR EACH ROW
BEGIN
    UPDATE Objeto
    SET status = NEW.status
    WHERE id_objeto = NEW.id_objeto;
END //
DELIMITER ;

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