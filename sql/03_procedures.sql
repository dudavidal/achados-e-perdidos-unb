SET NAMES utf8mb4;

DELIMITER //

-- Lista objetos pelo status informado, permitindo consultar uma situação específica do sistema.
DROP PROCEDURE IF EXISTS `sp_listar_objetos_por_status` //
CREATE PROCEDURE `sp_listar_objetos_por_status`(
    IN p_status VARCHAR(30)
)
BEGIN
    SELECT
        id_objeto,
        titulo,
        marca,
        cor,
        status,
        data_cadastro
    FROM Objeto
    WHERE status = p_status
    ORDER BY data_cadastro DESC;
END //

-- Lista todas as reivindicações pendentes com os dados básicos do reclamante e do objeto.
DROP PROCEDURE IF EXISTS `sp_listar_reivindicacoes_pendentes` //
CREATE PROCEDURE `sp_listar_reivindicacoes_pendentes`()
BEGIN
    SELECT
        id_reivindicacao,
        nome_reclamante,
        objeto,
        data_solicitacao,
        descricao_comprovacao
    FROM vw_reivindicacoes_pendentes
    ORDER BY data_solicitacao;
END //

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