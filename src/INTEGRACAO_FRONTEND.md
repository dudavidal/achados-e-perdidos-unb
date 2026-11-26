# Integração da interface — SIPA-UnB

## Exemplo de CRUD implementado: Usuário

O fluxo completo abaixo é o modelo a seguir para as outras entidades:

```text
pages/01_Usuarios_Funcionarios.py
  → services/usuario_service.py       (validação e regras de entrada)
  → repositories/usuario_repository.py (SQL parametrizado)
  → database/conexao.py                (conexão MySQL)
  → tabela Usuario
```

| Camada | Arquivo | Responsabilidade |
| --- | --- | --- |
| Modelo | `src/models/usuario.py` | `Usuario.from_row()`, `to_dict()` e os tipos de usuário |
| Serviço | `src/services/usuario_service.py` | `texto()`, `validar_id()`, `montar_usuario()` e as funções `listar`, `buscar`, `criar`, `atualizar`, `excluir` |
| Repositório | `src/repositories/usuario_repository.py` | `listar`, `buscar_por_id`, `inserir`, `atualizar`, `excluir` |
| Conexão | `src/database/conexao.py` | lê `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` |
| Tela | `src/pages/01_Usuarios_Funcionarios.py` | consulta com filtros, cadastro, carregar/editar e excluir |

Na tela de Usuários:

- **Consultar** chama `usuario_service.listar()` e preenche a tabela com registros reais.
- **Cadastrar** chama `usuario_service.criar()` e mostra o ID gerado pelo banco.
- **Carregar dados** chama `usuario_service.buscar()` e preenche o formulário de edição.
- **Salvar alterações** chama `usuario_service.atualizar()`.
- **Excluir** fica em um card separado: informa o ID, clica em **Ver dados** para conferir as informações e depois escolhe **Excluir usuário** ou **Cancelar**. A exclusão usa o ID do registro conferido e chama `usuario_service.excluir()`.

Erros de validação aparecem como `st.warning`; erros de banco aparecem como `st.error`. Não há dado semeado nem sucesso simulado.

## Como replicar para outra entidade

1. Criar/criar o modelo em `src/models/` com `from_row()` e `to_dict()`.
2. Criar o serviço em `src/services/` com validação e funções de caso de uso.
3. Criar o repositório em `src/repositories/` com SQL parametrizado e sem regras de tela.
4. Usar `database.conexao.conectar()` — não abrir conexão dentro da página.
5. Trocar os avisos visuais do formulário pelas chamadas ao serviço.
6. Manter a tela livre de SQL.

## Telas que continuam apenas visuais

Objetos, Registros, Reivindicações e devoluções, Cadastros auxiliares e Consultas seguem com filtros, formulários, tabelas vazias e mensagens de integração. A aba **Funcionários** também continua visual; só a aba **Usuários** recebeu CRUD real.

## Configuração necessária

- Instalar `mysql-connector-python` (já listado em `requirements.txt`).
- Rodar `sql/01_schema.sql` no MySQL.
- Definir as variáveis de ambiente listadas em `.env.example` e no `README.md`.

Nenhum arquivo de SQL, schema, views, procedures, triggers, models de outras entidades, services de outras entidades ou repositories de outras entidades foi alterado.
