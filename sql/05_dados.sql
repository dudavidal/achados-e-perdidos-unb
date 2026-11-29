SET NAMES utf8mb4;

-- SIPA-UnB - populacao inicial do banco de dados
-- Execute depois de sql/01_schema.sql, com as tabelas vazias.
-- Todas as pessoas e documentos abaixo sao ficticios.
-- As fotografias NAO entram neste arquivo: elas sao inseridas depois por
-- sql/06_inserir_anexos.py, que le os arquivos de sql/anexos/ como binario.
-- A integridade referencial permanece habilitada durante toda a carga.

START TRANSACTION;

-- 1. Usuario (20): servidores, funcionarios, alunos e visitantes.
-- CPFs ficticios padronizados com 11 digitos, sem pontuacao.
INSERT INTO `Usuario` (`id_usuario`, `cpf`, `nome`, `email`, `telefone`, `tipo_usuario`) VALUES
 (1, '11144400001', 'Ana Paula Ribeiro', 'ana.ribeiro@unb.br', '(61) 99901-0001', 'Servidor'),
 (2, '22255500002', 'Carlos Eduardo Lima', 'carlos.lima@unb.br', '(61) 99901-0002', 'Servidor'),
 (3, '33366600003', 'Fernanda Alves Souza', 'fernanda.souza@unb.br', '(61) 99901-0003', 'Servidor'),
 (4, '44477700004', 'Gustavo Henrique Martins', 'gustavo.martins@unb.br', '(61) 99901-0004', 'Servidor'),
 (5, '55588800005', 'Juliana Castro Pereira', 'juliana.pereira@unb.br', '(61) 99901-0005', 'Servidor'),
 (6, '66699900006', 'Lucas Andrade Costa', 'lucas.costa@unb.br', '(61) 99901-0006', 'Servidor'),
 (7, '12345600007', 'Mariana Freitas Nunes', 'mariana.nunes@unb.br', '(61) 99901-0007', 'Funcionário'),
 (8, '23456700008', 'Rafael Monteiro Dias', 'rafael.dias@unb.br', '(61) 99901-0008', 'Funcionário'),
 (9, '34567800009', 'Tatiane Gomes Rocha', 'tatiane.rocha@unb.br', '(61) 99901-0009', 'Funcionário'),
 (10, '45678900010', 'Vinicius Barbosa Leal', 'vinicius.leal@unb.br', '(61) 99901-0010', 'Funcionário'),
 (11, '56789000011', 'Beatriz Ferreira Nascimento', 'beatriz.nascimento@aluno.unb.br', '(61) 99902-0011', 'Aluno'),
 (12, '67890100012', 'Diego Araujo Mendes', 'diego.mendes@aluno.unb.br', '(61) 99902-0012', 'Aluno'),
 (13, '78901200013', 'Elisa Moreira Cardoso', 'elisa.cardoso@aluno.unb.br', '(61) 99902-0013', 'Aluno'),
 (14, '89012300014', 'Felipe Rocha Aguiar', 'felipe.aguiar@aluno.unb.br', '(61) 99902-0014', 'Aluno'),
 (15, '90123400015', 'Gabriela Martins Pinto', 'gabriela.pinto@aluno.unb.br', '(61) 99902-0015', 'Aluno'),
 (16, '11223300016', 'Helena Vasconcelos', 'helena.vasconcelos@aluno.unb.br', '(61) 99902-0016', 'Aluno'),
 (17, '22334400017', 'Isabela Correia', 'isabela.correia@email.com', '(61) 99903-0017', 'Visitante'),
 (18, '33445500018', 'Joao Pedro Fonseca', 'joao.fonseca@email.com', '(61) 99903-0018', 'Visitante'),
 (19, '44556600019', 'Karla Siqueira', 'karla.siqueira@email.com', NULL, 'Visitante'),
 (20, '55667700020', 'Marcelo Tavares', 'marcelo.tavares@email.com', NULL, 'Visitante');

-- 2. Local (16): quatro blocos em cada um dos quatro campi.
INSERT INTO `Local` (`id_local`, `campus`, `bloco_predio`, `ponto_referencia`) VALUES
 (1, 'Darcy Ribeiro', 'ICC Norte', 'Ao lado do auditrio principal'),
 (2, 'Darcy Ribeiro', 'ICC Sul', 'Em frente a biblioteca central'),
 (3, 'Darcy Ribeiro', 'FGA', 'Proximo ao restaurante universitario'),
 (4, 'Darcy Ribeiro', 'FT', NULL),
 (5, 'Ceilandia', 'Bloco A', 'Proximo a recepcao'),
 (6, 'Ceilandia', 'Bloco B', 'Corredor central'),
 (7, 'Ceilandia', 'Bloco C', 'Ao lado da lanchonete'),
 (8, 'Ceilandia', 'Auditorio', NULL),
 (9, 'Gama', 'Bloco G1', 'Proximo a secretaria'),
 (10, 'Gama', 'Bloco G2', 'Patio central'),
 (11, 'Gama', 'Laboratorios', 'Corredor leste'),
 (12, 'Gama', 'Cantina', NULL),
 (13, 'Planaltina', 'Bloco P1', 'Entrada principal'),
 (14, 'Planaltina', 'Bloco P2', 'Em frente a biblioteca'),
 (15, 'Planaltina', 'Salas de aula', 'Corredor norte'),
 (16, 'Planaltina', 'Quadra', NULL);

-- 3. PostoColeta (4): um posto por campus, ligado a um Local.
INSERT INTO `PostoColeta` (`id_posto`, `id_local`, `nome_posto`, `horario_funcionamento`, `telefone`) VALUES
 (1, 1, 'Posto Central Darcy Ribeiro', 'Seg a Sex, 08h as 18h', '(61) 3344-1101'),
 (2, 5, 'Posto Ceilandia', 'Seg a Sex, 09h as 17h', '(61) 3344-1102'),
 (3, 9, 'Posto Gama', 'Seg a Sex, 08h as 16h', NULL),
 (4, 13, 'Posto Planaltina', 'Seg a Sex, 10h as 18h', '(61) 3344-1104');

-- 4. Funcionario (10): um vinculo por usuario, sem repetir id_usuario.
INSERT INTO `Funcionario` (`id_funcionario`, `id_usuario`, `id_posto`, `matricula_servidor`, `cargo`) VALUES
 (1, 1, 1, 'MAT20260001', 'Coordenador'),
 (2, 2, 1, 'MAT20260002', 'Atendente'),
 (3, 3, 2, 'MAT20260003', 'Supervisor'),
 (4, 4, 2, 'MAT20260004', 'Atendente'),
 (5, 5, 3, 'MAT20260005', 'Coordenador'),
 (6, 6, 3, 'MAT20260006', 'Assistente'),
 (7, 7, 4, 'MAT20260007', 'Atendente'),
 (8, 8, 4, 'MAT20260008', 'Tecnico'),
 (9, 9, 1, 'MAT20260009', 'Assistente'),
 (10, 10, 2, 'MAT20260010', 'Atendente');

-- 5. Categoria (12).
INSERT INTO `Categoria` (`id_categoria`, `nome_categoria`, `descricao`) VALUES
 (1, 'Eletronicos', 'Celulares, notebooks, carregadores e acessorios'),
 (2, 'Livros e cadernos', 'Material de estudo em geral'),
 (3, 'Mochilas e bolsas', 'Mochilas, bolsas e capas'),
 (4, 'Chaves', 'Chaves residenciais e chaveiros'),
 (5, 'Roupas', 'Casacos, bones, tenis e pecas de vestuario'),
 (6, 'Acessorios', 'Relogios e acessorios pessoais'),
 (7, 'Garrafas térmicas', NULL),
 (8, 'Calculadoras', 'Calculadoras e instrumentos de calculo'),
 (9, 'Carteiras e documentos', 'Carteiras, documentos e portadocumentos'),
 (10, 'Guarda-chuvas', 'Guarda-chuvas e capas de chuva'),
 (11, 'Oculos', 'Oculos de grau e de sol'),
 (12, 'Esportes e lazer', 'Bicicletas, lanternas e artigos esportivos');

-- 6. Objeto (30). Status segue os valores usados pela interface:
-- Registrado, Encontrado, Ativo, Em devolução e Devolvido.
INSERT INTO `Objeto` (`id_objeto`, `id_categoria`, `titulo`, `descricao`, `marca`, `cor`, `status`, `data_cadastro`) VALUES
 (1, 3, 'Mochila preta', 'Mochila com duas alcas e bolso frontal', 'Wenz', 'Preta', 'Devolvido', '2026-09-22 08:30:00'),
 (2, 1, 'Celular preto', 'Smartphone com tela trincada no canto', 'Motorola', 'Preto', 'Devolvido', '2026-09-23 09:10:00'),
 (3, 1, 'Fone de ouvido sem fio', 'Fone bluetooth com estojo de carregamento', 'JBL', 'Branco', 'Devolvido', '2026-09-24 10:20:00'),
 (4, 7, 'Garrafa térmica azul', 'Garrafa termica de aco inox com tampa azul', 'Stanley', 'Azul', 'Devolvido', '2026-09-25 11:40:00'),
 (5, 10, 'Guarda-chuva preto', 'Guarda-chuva automatico com cabo de madeira', 'Samsonite', 'Preto', 'Devolvido', '2026-09-26 14:00:00'),
 (6, 11, 'Óculos de grau', 'Oculos com armacao reforcada e lentes grossas', 'Chilli Beans', 'Preto', 'Devolvido', '2026-09-27 15:30:00'),
 (7, 2, 'Estojo escolar', 'Estojo com canetas, lapis e borracha', 'Faber-Castell', 'Azul', 'Devolvido', '2026-09-28 09:50:00'),
 (8, 8, 'Calculadora científica', 'Calculadora com capa e duas pilhas', 'Casio', 'Cinza', 'Devolvido', '2026-09-29 16:10:00'),
 (9, 4, 'Chaves residenciais', 'Tres chaves com chaveiro de metal', NULL, 'Prata', 'Em devolução', '2026-09-30 10:05:00'),
 (10, 5, 'Casaco cinza', 'Casaco de felpa com bolso no peito', 'Hering', 'Cinza', 'Em devolução', '2026-10-01 13:25:00'),
 (11, 9, 'Carteira marrom', 'Carteira de couro com documentos', NULL, 'Marrom', 'Encontrado', '2026-10-02 08:45:00'),
 (12, 1, 'Carregador USB-C', 'Carregador de parede com cabo USB-C', 'Samsung', 'Branco', 'Encontrado', '2026-10-03 11:15:00'),
 (13, 1, 'Notebook prata', 'Notebook com adesivo na tampa', 'Lenovo', 'Prata', 'Encontrado', '2026-10-04 14:35:00'),
 (14, 6, 'Relógio de pulso', 'Relogio analogico com pulseira de couro', 'Casio', 'Preto', 'Encontrado', '2026-10-05 09:40:00'),
 (15, 2, 'Livro de programação', 'Livro com dedicatoria na primeira pagina', NULL, 'Azul', 'Encontrado', '2026-10-06 15:55:00'),
 (16, 2, 'Caderno universitario', 'Caderno de 200 folhas com etiqueta', 'Moleskine', 'Preto', 'Registrado', '2026-10-20 10:00:00'),
 (17, 2, 'Caneta tinteiro', 'Caneta com tinta azul e tampa', 'Bic', 'Azul', 'Registrado', '2026-10-22 11:20:00'),
 (18, 1, 'Fone com fio', 'Fone de ouvido com conector P2', 'Philips', 'Preto', 'Registrado', '2026-10-24 13:40:00'),
 (19, 1, 'Tablet branco', 'Tablet com capa protetora', 'Samsung', 'Branco', 'Registrado', '2026-10-26 09:15:00'),
 (20, 3, 'Bolsa de lapis', 'Bolsa com varios compartimentos', NULL, 'Verde', 'Registrado', '2026-10-28 16:05:00'),
 (21, 5, 'Bone azul', 'Bone com aba curta e logo bordado', 'Nike', 'Azul', 'Ativo', '2026-11-02 08:20:00'),
 (22, 5, 'Tenis branco', 'Tenis esportivo numero 39', 'Adidas', 'Branco', 'Ativo', '2026-11-04 10:45:00'),
 (23, 12, 'Bicicleta urbana', 'Bicicleta com cadeado preso no quadro', 'Caloi', 'Vermelho', 'Ativo', '2026-11-06 14:15:00'),
 (24, 7, 'Garrafa de vidro', 'Garrafa de vidro com tampa de cortica', NULL, 'Transparente', 'Registrado', '2026-11-12 09:30:00'),
 (25, 4, 'Chaveiro com pingente', 'Chaveiro com pingente de chave', NULL, 'Dourado', 'Registrado', '2026-11-14 11:50:00'),
 (26, 11, 'Oculos de sol', 'Oculos de sol com lente escura', 'Ray-Ban', 'Preto', 'Registrado', '2026-11-16 15:20:00'),
 (27, 3, 'Mochila cinza', 'Mochila com compartimento para notebook', 'Olympikus', 'Cinza', 'Registrado', '2026-11-18 08:55:00'),
 (28, 3, 'Capa de notebook', 'Capa acolchoada de 15 polegadas', NULL, 'Preta', 'Registrado', '2026-11-20 13:10:00'),
 (29, 12, 'Lanterna recarregavel', 'Lanterna de LED com carregador', 'Black&Decker', 'Amarela', 'Registrado', '2026-11-22 10:35:00'),
 (30, 2, 'Caderno de capa dura', 'Caderno com marcador e elastico', 'Moleskine', 'Vermelho', 'Registrado', '2026-11-25 16:40:00');

-- 7. RegistroEncontro (20): objetos 1 a 20, com entregas anonimas e identificadas.
INSERT INTO `RegistroEncontro` (`id_registro`, `id_objeto`, `id_usuario_encontrou`, `id_posto`, `id_funcionario_recebeu`, `data_hora_entrega`, `local_exato_encontrado`, `status`) VALUES
 (1, 1, 11, 1, 1, '2026-10-06 09:20:00', 'Banco da entrada do ICC Norte', 'Devolvido'),
 (2, 2, 12, 1, 2, '2026-10-08 14:05:00', 'Mesa da recepcao do ICC Sul', 'Devolvido'),
 (3, 3, 13, 1, 3, '2026-10-10 10:40:00', 'Proximo ao elevador da FGA', 'Devolvido'),
 (4, 4, 14, 1, 4, '2026-10-12 16:30:00', 'Corredor da FT', 'Devolvido'),
 (5, 5, NULL, 2, 5, '2026-10-14 11:15:00', NULL, 'Devolvido'),
 (6, 6, 16, 2, 6, '2026-10-16 08:50:00', 'Sala 12 do Bloco B', 'Devolvido'),
 (7, 7, 17, 2, 7, '2026-10-18 13:25:00', 'Auditorio do campus Ceilandia', 'Devolvido'),
 (8, 8, NULL, 2, 8, '2026-10-20 15:10:00', NULL, 'Devolvido'),
 (9, 9, 19, 3, 9, '2026-10-22 09:45:00', 'Portaria do Bloco G1', 'Em devolução'),
 (10, 10, 20, 3, 10, '2026-10-24 17:00:00', 'Banco do patio do Bloco G2', 'Em devolução'),
 (11, 11, 11, 3, 1, '2026-10-27 10:05:00', 'Cantina do campus Gama', 'Encontrado'),
 (12, 12, NULL, 3, 2, '2026-10-30 12:30:00', NULL, 'Encontrado'),
 (13, 13, 13, 4, 3, '2026-11-02 14:55:00', 'Sala 05 do Bloco P1', 'Encontrado'),
 (14, 14, 14, 4, 4, '2026-11-05 09:10:00', 'Biblioteca do Bloco P2', 'Encontrado'),
 (15, 15, NULL, 4, 5, '2026-11-08 16:40:00', NULL, 'Encontrado'),
 (16, 16, 16, 4, 6, '2026-11-11 11:25:00', 'Corredor norte das salas', 'Encontrado'),
 (17, 17, 17, 1, 7, '2026-11-14 13:50:00', 'Auditorio do ICC Norte', 'Encontrado'),
 (18, 18, NULL, 2, 8, '2026-11-17 15:35:00', NULL, 'Encontrado'),
 (19, 19, 19, 3, 9, '2026-11-20 10:15:00', 'Laboratorio de informatica', 'Encontrado'),
 (20, 20, NULL, 4, 10, '2026-11-23 14:20:00', NULL, 'Encontrado');

-- 8. RegistroPerda (15): objetos 1 a 12 (tambem encontrados) e 21 a 23 (ainda nao encontrados).
INSERT INTO `RegistroPerda` (`id_perda`, `id_objeto`, `id_usuario`, `id_local`, `data_perda`, `descricao`, `data_registro`, `status`) VALUES
 (1, 1, 11, 2, '2026-10-01 18:20:00', 'Deixei a mochila embaixo da mesa da biblioteca', '2026-10-01 19:05:00', 'Devolvido'),
 (2, 2, 12, 1, '2026-10-03 17:40:00', 'Celular caiu do bolso no corredor', '2026-10-03 18:10:00', 'Devolvido'),
 (3, 3, 13, 3, '2026-10-05 12:15:00', 'Esqueci o fone na mesa do restaurante', '2026-10-05 12:50:00', 'Devolvido'),
 (4, 4, 14, 5, '2026-10-07 16:50:00', 'Garrafa termica ficou na sala de estudo', '2026-10-07 17:20:00', 'Devolvido'),
 (5, 5, 15, 6, '2026-10-09 19:10:00', 'Guarda-chuva esquecido na lanchonete', '2026-10-09 19:40:00', 'Devolvido'),
 (6, 6, 16, 7, '2026-10-11 13:30:00', 'Oculos deixados sobre a mesa', '2026-10-11 14:00:00', 'Devolvido'),
 (7, 7, 17, 8, '2026-10-13 15:45:00', 'Estojo esquecido apos a aula', '2026-10-13 16:15:00', 'Devolvido'),
 (8, 8, 18, 9, '2026-10-15 18:00:00', 'Calculadora ficou na sala do Bloco G1', '2026-10-15 18:30:00', 'Devolvido'),
 (9, 9, 19, 10, '2026-10-17 11:25:00', 'Chaves perdidas no patio', '2026-10-17 12:00:00', 'Em devolução'),
 (10, 10, 20, 11, '2026-10-19 17:50:00', 'Casaco esquecido no laboratorio', '2026-10-19 18:20:00', 'Em devolução'),
 (11, 11, 11, 12, '2026-10-22 14:40:00', 'Carteira deixada na cantina', '2026-10-22 15:10:00', 'Encontrado'),
 (12, 12, 12, 13, '2026-10-25 16:20:00', 'Carregador esquecido na entrada', '2026-10-25 16:55:00', 'Encontrado'),
 (13, 21, 13, 14, '2026-11-03 09:15:00', 'Bone deixado na biblioteca', '2026-11-03 10:00:00', 'Ativo'),
 (14, 22, 14, 15, '2026-11-05 15:40:00', 'Tenis esquecido na sala de aula', '2026-11-05 16:20:00', 'Ativo'),
 (15, 23, 15, 16, '2026-11-07 11:05:00', 'Bicicleta deixada perto da quadra', '2026-11-07 12:00:00', 'Ativo');

-- 9. Reivindicacao (15): 10 aprovadas, 2 recusadas e 3 pendentes.
-- So as aprovadas geram devolucao. Tres solicitacoes nao tem perda vinculada.
INSERT INTO `Reivindicacao` (`id_reivindicacao`, `id_registro`, `id_usuario_reclamante`, `id_perda`, `data_solicitacao`, `descricao_comprovacao`, `status_analise`) VALUES
 (1, 1, 11, 1, '2026-10-06 15:30:00', 'Mochila preta Wenz com etiqueta com o nome da aluna', 'Aprovada'),
 (2, 2, 12, 2, '2026-10-08 16:20:00', 'Celular preto Motorola com tela trincada no canto inferior', 'Aprovada'),
 (3, 3, 13, 3, '2026-10-10 12:10:00', 'Fone JBL branco com riscos no estojo', 'Aprovada'),
 (4, 4, 14, 4, '2026-10-12 17:45:00', 'Garrafa Stanley azul com adesivo da turma', 'Aprovada'),
 (5, 5, 15, 5, '2026-10-14 14:25:00', 'Guarda-chuva preto com cabo de madeira', 'Aprovada'),
 (6, 6, 16, 6, '2026-10-16 11:50:00', 'Oculos Chilli Beans com grau alto e armacao preta', 'Aprovada'),
 (7, 7, 17, 7, '2026-10-18 15:10:00', 'Estojo azul com caneta Faber-Castell personalizada', 'Aprovada'),
 (8, 8, 18, 8, '2026-10-20 16:40:00', 'Calculadora Casio com capa raspada', 'Aprovada'),
 (9, 9, 19, 9, '2026-10-22 11:35:00', 'Tres chaves com chaveiro de metal gravado', 'Aprovada'),
 (10, 10, 20, 10, '2026-10-24 18:05:00', 'Casaco Hering cinza com mancha na manga', 'Aprovada'),
 (11, 11, 11, 11, '2026-10-27 13:20:00', 'Carteira marrom, mas os documentos apresentados nao conferem', 'Recusada'),
 (12, 12, 12, 12, '2026-10-30 15:05:00', 'Carregador Samsung branco, sem comprovante de compra', 'Recusada'),
 (13, 13, 13, NULL, '2026-11-02 16:10:00', 'Notebook Lenovo prata com adesivo na tampa', 'Pendente'),
 (14, 14, 14, NULL, '2026-11-05 10:45:00', 'Relogio Casio com pulseira de couro', 'Pendente'),
 (15, 15, 15, NULL, '2026-11-08 17:30:00', 'Livro com dedicatoria manuscrita na primeira pagina', 'Pendente');

-- 10. Atendimento (12): analises das reivindicacoes 1 a 12.
INSERT INTO `Atendimento` (`id_atendimento`, `id_reivindicacao`, `id_funcionario`, `data_atendimento`, `resultado`, `observacao`) VALUES
 (1, 1, 1, '2026-10-07 09:00:00', 'Aprovado', 'Comprovacao conferida com a etiqueta interna'),
 (2, 2, 2, '2026-10-09 10:15:00', 'Aprovado', 'Numero da tela confere com o registro'),
 (3, 3, 3, '2026-10-11 08:40:00', 'Aprovado', 'Estojo reconhecido pela aluna'),
 (4, 4, 4, '2026-10-13 14:20:00', 'Aprovado', 'Adesivo da turma confere'),
 (5, 5, 5, '2026-10-15 09:55:00', 'Aprovado', 'Cabo de madeira confirmado'),
 (6, 6, 6, '2026-10-17 11:30:00', 'Aprovado', 'Grau das lentes conferido'),
 (7, 7, 7, '2026-10-19 08:25:00', 'Aprovado', 'Nome gravado na caneta'),
 (8, 8, 8, '2026-10-21 15:40:00', 'Aprovado', 'Numero de serie confere'),
 (9, 9, 9, '2026-10-23 10:10:00', 'Aprovado', 'Gravacao do chaveiro confere'),
 (10, 10, 10, '2026-10-25 16:05:00', 'Aprovado', 'Mancha na manga confere com a foto'),
 (11, 11, 1, '2026-10-28 09:35:00', 'Recusado', 'Documentos apresentados nao correspondem ao CPF informado'),
 (12, 12, 2, '2026-10-31 14:50:00', 'Recusado', 'Sem comprovante de propriedade do carregador');

-- 11. Devolucao (10): apenas reivindicacoes aprovadas, uma por reivindicacao.
INSERT INTO `Devolucao` (`id_devolucao`, `id_reivindicacao`, `id_funcionario_responsavel`, `descricao`, `data_devolucao`) VALUES
 (1, 1, 1, 'Mochila entregue a aluna apos conferencia', '2026-10-08 10:00:00'),
 (2, 2, 2, 'Celular entregue com tela danificada', '2026-10-10 11:30:00'),
 (3, 3, 3, 'Fone e estojo devolvidos', '2026-10-12 09:15:00'),
 (4, 4, 4, 'Garrafa termica entregue vazia', '2026-10-14 15:50:00'),
 (5, 5, 5, 'Guarda-chuva devolvido', '2026-10-16 10:25:00'),
 (6, 6, 6, 'Oculos entregues ao aluno', '2026-10-18 12:00:00'),
 (7, 7, 7, 'Estojo e material devolvidos', '2026-10-20 09:40:00'),
 (8, 8, 8, 'Calculadora devolvida com capa', '2026-10-22 16:15:00'),
 (9, 9, 9, 'Chaves entregues apos conferencia do chaveiro', '2026-10-24 11:05:00'),
 (10, 10, 10, 'Casaco entregue ao visitante', '2026-10-26 17:20:00');

-- 12. HistoricoStatus (38): apenas mudancas ja ocorridas.
-- O Trigger do grupo deve registrar as proximas alteracoes, sem repetir estas.
INSERT INTO `HistoricoStatus` (`id_historico`, `id_registro`, `id_funcionario`, `status_anterior`, `status_novo`, `data_alteracao`) VALUES
 (1, 1, 1, 'Registrado', 'Encontrado', '2026-10-06 09:20:00'),
 (2, 1, 1, 'Encontrado', 'Em devolução', '2026-10-06 15:30:00'),
 (3, 1, 1, 'Em devolução', 'Devolvido', '2026-10-08 10:00:00'),
 (4, 2, 2, 'Registrado', 'Encontrado', '2026-10-08 14:05:00'),
 (5, 2, 2, 'Encontrado', 'Em devolução', '2026-10-08 16:20:00'),
 (6, 2, 2, 'Em devolução', 'Devolvido', '2026-10-10 11:30:00'),
 (7, 3, 3, 'Registrado', 'Encontrado', '2026-10-10 10:40:00'),
 (8, 3, 3, 'Encontrado', 'Em devolução', '2026-10-10 12:10:00'),
 (9, 3, 3, 'Em devolução', 'Devolvido', '2026-10-12 09:15:00'),
 (10, 4, 4, 'Registrado', 'Encontrado', '2026-10-12 16:30:00'),
 (11, 4, 4, 'Encontrado', 'Em devolução', '2026-10-12 17:45:00'),
 (12, 4, 4, 'Em devolução', 'Devolvido', '2026-10-14 15:50:00'),
 (13, 5, 5, 'Registrado', 'Encontrado', '2026-10-14 11:15:00'),
 (14, 5, 5, 'Encontrado', 'Em devolução', '2026-10-14 14:25:00'),
 (15, 5, 5, 'Em devolução', 'Devolvido', '2026-10-16 10:25:00'),
 (16, 6, 6, 'Registrado', 'Encontrado', '2026-10-16 08:50:00'),
 (17, 6, 6, 'Encontrado', 'Em devolução', '2026-10-16 11:50:00'),
 (18, 6, 6, 'Em devolução', 'Devolvido', '2026-10-18 12:00:00'),
 (19, 7, 7, 'Registrado', 'Encontrado', '2026-10-18 13:25:00'),
 (20, 7, 7, 'Encontrado', 'Em devolução', '2026-10-18 15:10:00'),
 (21, 7, 7, 'Em devolução', 'Devolvido', '2026-10-20 09:40:00'),
 (22, 8, 8, 'Registrado', 'Encontrado', '2026-10-20 15:10:00'),
 (23, 8, 8, 'Encontrado', 'Em devolução', '2026-10-20 16:40:00'),
 (24, 8, 8, 'Em devolução', 'Devolvido', '2026-10-22 16:15:00'),
 (25, 9, 9, 'Registrado', 'Encontrado', '2026-10-22 09:45:00'),
 (26, 9, 9, 'Encontrado', 'Em devolução', '2026-10-22 11:35:00'),
 (27, 10, 10, 'Registrado', 'Encontrado', '2026-10-24 17:00:00'),
 (28, 10, 10, 'Encontrado', 'Em devolução', '2026-10-24 18:05:00'),
 (29, 11, 1, 'Registrado', 'Encontrado', '2026-10-27 10:05:00'),
 (30, 12, 2, 'Registrado', 'Encontrado', '2026-10-30 12:30:00'),
 (31, 13, 3, 'Registrado', 'Encontrado', '2026-11-02 14:55:00'),
 (32, 14, 4, 'Registrado', 'Encontrado', '2026-11-05 09:10:00'),
 (33, 15, NULL, 'Registrado', 'Encontrado', '2026-11-08 16:40:00'),
 (34, 16, 6, 'Registrado', 'Encontrado', '2026-11-11 11:25:00'),
 (35, 17, 7, 'Registrado', 'Encontrado', '2026-11-14 13:50:00'),
 (36, 18, 8, 'Registrado', 'Encontrado', '2026-11-17 15:35:00'),
 (37, 19, 9, 'Registrado', 'Encontrado', '2026-11-20 10:15:00'),
 (38, 20, NULL, 'Registrado', 'Encontrado', '2026-11-23 14:20:00');

COMMIT;

-- 13. Anexo: sem registros neste arquivo.
-- O script sql/06_inserir_anexos.py le as imagens de sql/anexos/ e grava o
-- conteudo binario real na coluna LONGBLOB. Mapeamento usado pelo script:
--   mochila_preta.jpg       -> Objeto 1
--   celular_preto.jpg       -> Objeto 2
--   fone_bluetooth.jpg      -> Objeto 3
--   garrafa_azul.jpg        -> Objeto 4
--   guarda_chuva_preto.jpg  -> Objeto 5
--   oculos_grau.jpg         -> Objeto 6
--   estojo_escolar.jpg      -> Objeto 7
--   calculadora_cientifica.jpg -> Objeto 8
--   chaves_residenciais.jpg -> Objeto 9
--   casaco_cinza.jpg        -> Objeto 10
--   carteira_marrom.jpg     -> Objeto 11
--   carregador_usb_c.jpg    -> Objeto 12
--   notebook_prata.jpg      -> Objeto 13
--   relogio_pulso.jpg       -> Objeto 14
--   livro_programacao.jpg   -> Objeto 15

-- =====================================================================
-- Consultas de verificacao
-- =====================================================================

-- Q1. Quantidade de registros por tabela.
SELECT 'Usuario' AS tabela, COUNT(*) AS registros FROM Usuario
UNION ALL SELECT 'Local', COUNT(*) FROM Local
UNION ALL SELECT 'PostoColeta', COUNT(*) FROM PostoColeta
UNION ALL SELECT 'Funcionario', COUNT(*) FROM Funcionario
UNION ALL SELECT 'Categoria', COUNT(*) FROM Categoria
UNION ALL SELECT 'Objeto', COUNT(*) FROM Objeto
UNION ALL SELECT 'RegistroEncontro', COUNT(*) FROM RegistroEncontro
UNION ALL SELECT 'RegistroPerda', COUNT(*) FROM RegistroPerda
UNION ALL SELECT 'Reivindicacao', COUNT(*) FROM Reivindicacao
UNION ALL SELECT 'Atendimento', COUNT(*) FROM Atendimento
UNION ALL SELECT 'Devolucao', COUNT(*) FROM Devolucao
UNION ALL SELECT 'Anexo', COUNT(*) FROM Anexo
UNION ALL SELECT 'HistoricoStatus', COUNT(*) FROM HistoricoStatus
ORDER BY tabela;

-- Q2. Objetos por categoria e status.
SELECT c.nome_categoria, o.status, COUNT(*) AS objetos
FROM Objeto o
JOIN Categoria c ON c.id_categoria = o.id_categoria
GROUP BY c.nome_categoria, o.status
ORDER BY c.nome_categoria, o.status;

-- Q3. Registros de encontro por campus.
SELECT l.campus,
       COUNT(*) AS encontros,
       SUM(CASE WHEN e.id_usuario_encontrou IS NULL THEN 1 ELSE 0 END) AS anonimos,
       SUM(CASE WHEN e.id_usuario_encontrou IS NOT NULL THEN 1 ELSE 0 END) AS identificados
FROM RegistroEncontro e
JOIN PostoColeta p ON p.id_posto = e.id_posto
JOIN Local l ON l.id_local = p.id_local
GROUP BY l.campus
ORDER BY l.campus;

-- Q4. Reivindicoes por situacao.
SELECT status_analise, COUNT(*) AS reivindicacoes
FROM Reivindicacao
GROUP BY status_analise
ORDER BY status_analise;

-- Q5. Objetos devolvidos (encontro -> reivindicacao -> devolucao).
SELECT o.id_objeto, o.titulo, d.id_devolucao, d.data_devolucao
FROM Devolucao d
JOIN Reivindicacao r ON r.id_reivindicacao = d.id_reivindicacao
JOIN RegistroEncontro e ON e.id_registro = r.id_registro
JOIN Objeto o ON o.id_objeto = e.id_objeto
ORDER BY d.data_devolucao;

-- Q6. Entregas anonimas e identificadas.
SELECT CASE WHEN id_usuario_encontrou IS NULL THEN 'Anonima' ELSE 'Identificada' END AS tipo_entrega,
       COUNT(*) AS entregas
FROM RegistroEncontro
GROUP BY tipo_entrega;

-- Q7. Consistencia dos relacionamentos (todos os valores devem ser 0).
SELECT 'Posto sem local' AS verificacao, COUNT(*) AS problemas FROM PostoColeta p LEFT JOIN Local l ON l.id_local = p.id_local WHERE l.id_local IS NULL
UNION ALL SELECT 'Funcionario sem usuario', COUNT(*) FROM Funcionario f LEFT JOIN Usuario u ON u.id_usuario = f.id_usuario WHERE u.id_usuario IS NULL
UNION ALL SELECT 'Objeto sem categoria', COUNT(*) FROM Objeto o LEFT JOIN Categoria c ON c.id_categoria = o.id_categoria WHERE c.id_categoria IS NULL
UNION ALL SELECT 'Encontro sem objeto', COUNT(*) FROM RegistroEncontro e LEFT JOIN Objeto o ON o.id_objeto = e.id_objeto WHERE o.id_objeto IS NULL
UNION ALL SELECT 'Perda sem objeto', COUNT(*) FROM RegistroPerda p LEFT JOIN Objeto o ON o.id_objeto = p.id_objeto WHERE o.id_objeto IS NULL
UNION ALL SELECT 'Reivindicacao sem encontro', COUNT(*) FROM Reivindicacao r LEFT JOIN RegistroEncontro e ON e.id_registro = r.id_registro WHERE e.id_registro IS NULL
UNION ALL SELECT 'Atendimento sem reivindicacao', COUNT(*) FROM Atendimento a LEFT JOIN Reivindicacao r ON r.id_reivindicacao = a.id_reivindicacao WHERE r.id_reivindicacao IS NULL
UNION ALL SELECT 'Devolucao sem reivindicacao', COUNT(*) FROM Devolucao d LEFT JOIN Reivindicacao r ON r.id_reivindicacao = d.id_reivindicacao WHERE r.id_reivindicacao IS NULL
UNION ALL SELECT 'Historico sem encontro', COUNT(*) FROM HistoricoStatus h LEFT JOIN RegistroEncontro e ON e.id_registro = h.id_registro WHERE e.id_registro IS NULL
UNION ALL SELECT 'Devolucao sem aprovacao', COUNT(*) FROM Devolucao d JOIN Reivindicacao r ON r.id_reivindicacao = d.id_reivindicacao WHERE r.status_analise <> 'Aprovada'
UNION ALL SELECT 'Anexo sem destino', COUNT(*) FROM Anexo a WHERE a.id_objeto IS NULL AND a.id_devolucao IS NULL;

-- Q8. Quantidade de anexos armazenados (0 ate rodar o script das imagens).
SELECT COUNT(*) AS anexos_armazenados,
       SUM(CASE WHEN arquivo IS NOT NULL THEN 1 ELSE 0 END) AS com_conteudo_binario
FROM Anexo;

-- Q9. Tamanho em bytes dos arquivos binarios inseridos.
SELECT COALESCE(SUM(OCTET_LENGTH(arquivo)), 0) AS total_bytes,
       COALESCE(MIN(OCTET_LENGTH(arquivo)), 0) AS menor_arquivo_bytes,
       COALESCE(MAX(OCTET_LENGTH(arquivo)), 0) AS maior_arquivo_bytes
FROM Anexo;

-- Q10. Objetos com e sem fotografia (apos a insercao dos anexos).
SELECT CASE WHEN a.id_anexo IS NULL THEN 'Sem fotografia' ELSE 'Com fotografia' END AS situacao,
       COUNT(DISTINCT o.id_objeto) AS objetos
FROM Objeto o
LEFT JOIN Anexo a ON a.id_objeto = o.id_objeto
GROUP BY situacao;
