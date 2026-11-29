# Achados e Perdidos UnB

Sistema para registrar objetos perdidos e encontrados na UnB (CIC0097). A interface abre direto, sem login.

## Como rodar

### 1. Instale o Python

Use Python 3.10 ou mais recente. Na pasta do projeto:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

No Linux ou macOS, ative com `source .venv/bin/activate`.

### 2. Configure o MySQL

Precisa de um MySQL 8 rodando na porta 3306. Copie o arquivo de exemplo e preencha a senha real:

```powershell
Copy-Item .env.example .env
```

Edite o `.env`:

```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=sua_senha
DB_NAME=achados_e_perdidos
```

Crie o banco uma vez, no MySQL:

```sql
CREATE DATABASE achados_e_perdidos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. Crie as tabelas e insira os dados

Execute os arquivos nesta ordem:

1. `sql/01_schema.sql` — cria as 13 tabelas
2. `sql/05_dados.sql` — insere os dados de teste
3. `python sql/06_inserir_anexos.py` — grava as fotos de `sql/anexos/`

Se você estiver reaproveitando um banco antigo que mostra `Funcion?rio`, execute `sql/07_corrigir_codificacao.sql` uma vez. Em um banco recém-criado, não precisa.

### 4. Abra o sistema

```bash
streamlit run src/main.py
```

Acesse `http://localhost:8501`. Para encerrar, dê `Ctrl+C` no terminal.

## Como usar

O menu fica na lateral:

- **Início** — apresentação do sistema
- **Cadastros** — usuários/funcionários e objetos
- **Operações** — registros de encontro e perda, reivindicações e devoluções
- **Auxiliares e consultas** — categorias, locais, postos de coleta, histórico e relatórios Q1 a Q10

Em cada tela: use a busca e os filtros, clique em uma linha da tabela e depois em **Cadastrar**, **Editar** ou **Excluir**. A edição abre com os dados atuais e a exclusão pede confirmação. Os seletores mostram nomes e descrições, então não é preciso digitar IDs.

## Onde está cada coisa

- `src/main.py` — abre o app e monta o menu
- `src/pages/` — telas do sistema
- `src/ui_crud.py` — padrão de busca, tabela, filtros e formulários
- `src/database/`, `src/repositories/`, `src/services/`, `src/models/` — acesso ao banco
- `sql/` — scripts, dados de teste e fotos

## Uso de IA

A preencher pelo grupo.

## Equipe

Maria Eduarda Vidal Macedo de Brito · Pablo Rafael Nunes Oliveria · Renan de Almeida Freire

**UnB · CIC0097 · 2026.2**
