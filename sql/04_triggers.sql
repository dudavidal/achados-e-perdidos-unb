-- Triggers do SIPA-UnB.
--
-- HistoricoStatus registra automaticamente as mudanças de status de
-- RegistroEncontro. O gatilho dispara tanto na edição manual quanto na
-- devolução (devolucao_service atualiza o encontro dentro da transação).
-- A aplicação não insere nessa tabela: o trigger é a única fonte de histórico,
-- evitando duplicidade. Se o status não mudar, nenhuma linha é gravada.
--
-- id_funcionario: na devolução, usa o responsável registrado em Devolucao;
-- nas demais alterações, usa quem recebeu o objeto no encontro. Sem fonte
-- confiável, a coluna permanece NULL (prevista no schema).

DROP TRIGGER IF EXISTS `trg_registro_encontro_status`;

CREATE TRIGGER `trg_registro_encontro_status`
BEFORE UPDATE ON `RegistroEncontro`
FOR EACH ROW
INSERT INTO `HistoricoStatus`
    (`id_registro`, `id_funcionario`, `status_anterior`, `status_novo`)
SELECT
    NEW.`id_registro`,
    COALESCE(
        (
            SELECT d.`id_funcionario_responsavel`
            FROM `Reivindicacao` r
            JOIN `Devolucao` d ON d.`id_reivindicacao` = r.`id_reivindicacao`
            WHERE r.`id_registro` = NEW.`id_registro`
            ORDER BY d.`id_devolucao` DESC
            LIMIT 1
        ),
        NEW.`id_funcionario_recebeu`
    ),
    OLD.`status`,
    NEW.`status`
FROM DUAL
WHERE OLD.`status` <> NEW.`status`;
