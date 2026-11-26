# Pendências de integração — SIPA-UnB

## Fonte de verdade do esquema

`sql/01_schema.sql` contém o script SQL da seção 4.0, com as 13 tabelas do SIPA-UnB.
Nenhuma outra tela ou arquivo deve redefinir esse esquema. O frontend deve tratar os
nomes de tabelas, colunas, tipos, chaves e restrições como fixos até autorização explícita
da equipe de banco de dados.

## Pendências do banco de dados

A tabela `Usuario` não possui colunas para:

- hash da senha;
- matrícula de estudante;
- vínculo com a universidade.

Esses dados já aparecem no formulário de cadastro, mas **não podem ser inventados no
esquema**. A responsável pelo banco precisa decidir se serão adicionadas colunas em
`Usuario`, criada uma tabela complementar ou se o cadastro será tratado de outra forma.
Até lá, `autenticar()` e `cadastrar()` continuam como stub e o cadastro não é persistido.

## Regras do esquema que o frontend deve respeitar

- Chaves primárias `id_*` são geradas automaticamente pelo MySQL (`AUTO_INCREMENT`).
  Os formulários não devem enviar esses valores.
- `RegistroEncontro.id_usuario_encontrou` é anulável: a entrega anônima é permitida.
- `RegistroEncontro.id_funcionario_recebeu` é obrigatório: toda entrega precisa de um
  funcionário responsável pelo recebimento.
- `Devolucao.id_reivindicacao` é `UNIQUE`: existe no máximo uma devolução por
  reivindicação.
- `Anexo.arquivo` é `LONGBLOB`: o upload deve tratar o conteúdo como binário, não como
  caminho de texto. A restrição `ck_anexo_destino` exige pelo menos um entre
  `id_objeto` e `id_devolucao`.
- Alterações de status devem ser registradas em `HistoricoStatus`; a interface não deve
  simular esse histórico.
- As restrições `ON DELETE RESTRICT` e `ON DELETE SET NULL` devem ser respeitadas pela
  camada de persistência; o frontend não deve oferecer exclusões que violem o esquema.

## Estado atual do frontend

- As oito telas (`01_Usuarios.py` a `08_Postos_Coleta.py`) estão implementadas e usam
  apenas `src/repositories/memoria.py`.
- Sessão, permissões, logout e painel de desenvolvimento isolado estão em `src/sessao.py`
  e `src/ui.py`. O painel só aparece com `SIPA_DEV_MODE=1`.
- A página inicial se adapta ao estado da sessão: sem login mostra o cartão de acesso;
  com login mostra o nome do usuário, o botão de sair e apenas as áreas permitidas.
- Nenhuma conexão definitiva com MySQL foi implementada e nenhum script SQL foi executado
  automaticamente.
- Nenhuma tela Streamlit contém comandos SQL diretos; toda persistência passa pela camada
  de repositories.

## Funções dos repositories provisórios a integrar

Substituir os repositories em memória pelos definitivos, mantendo as assinaturas:

- Usuário/funcionário: `listar_usuarios`, `criar_usuario`, `buscar_usuario`,
  `buscar_usuario_por_email`, `listar_funcionarios`, `criar_funcionario`,
  `listar_funcionarios_detalhados`, `buscar_funcionario_por_usuario`,
  `buscar_funcionario`.
- Objetos/local/postos/categorias: `criar_objeto`, `atualizar_objeto`,
  `excluir_objeto`, `pode_excluir_objeto`, `buscar_objeto`, `listar_objetos`,
  `listar_categorias`, `listar_locais`, `listar_postos`.
- Registros: `criar_registro_encontro`, `listar_registros_encontro`,
  `buscar_registro_encontro`, `criar_registro_perda`, `listar_registros_perda`.
- Reivindicações/devoluções: `criar_reivindicacao`, `listar_reivindicacoes`,
  `buscar_reivindicacao`, `decidir_reivindicacao`, `listar_aprovadas_sem_devolucao`,
  `criar_devolucao`, `listar_devolucoes`.
- Anexos/histórico: `anexar_objeto`, `anexar_devolucao`, `contar_anexos_objeto`,
  `listar_anexos_objeto`, `listar_anexos_devolucao`, `registrar_historico`,
  `listar_historico`.

## Pendências que dependem exclusivamente do banco

- Definir onde ficará o hash da senha, a matrícula de estudante e o vínculo universitário.
- Implementar `autenticar()` e `cadastrar()` no repository definitivo de usuário.
- Implementar a conexão MySQL e os repositories/services definitivos.
- Substituir `sessao.entrar()` pelo fluxo definitivo de autenticação sem alterar as telas.
