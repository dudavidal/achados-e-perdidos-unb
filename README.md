# Achados e Perdidos UnB

Um sistema para registrar objetos perdidos e encontrados na UnB. É um projeto da disciplina de Banco de Dados (CIC0097), feito para estudar modelagem e operações com banco.

A interface abre direto, sem login.

## Como rodar

Precisa ter Python 3.10 ou mais recente. Abra um terminal na pasta do projeto e rode:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run src/main.py
```

Depois abra o endereço que aparecer no terminal, normalmente `http://localhost:8501`.

Se o ambiente virtual já estiver ativo, pode pular os dois primeiros comandos. Para encerrar o app, dá um `Ctrl+C` no terminal.

## Banco de dados

Crie o banco no MySQL e aplique os scripts nesta ordem:

```bash
sql/01_schema.sql
sql/05_dados.sql
python sql/06_inserir_anexos.py
```

O nome padrão usado pelo app é `achados_e_perdidos`. Os arquivos `sql/02_views.sql`, `sql/03_procedures.sql` e `sql/04_triggers.sql` estão reservados aos objetos do banco; se o grupo criá-los, aplique-os depois.

Configure a conexão copiando `.env.example` para `.env` e preenchendo sua senha. O projeto carrega `.env` automaticamente (`python-dotenv`); depois disso, você pode abrir o Streamlit normalmente:

```bash
streamlit run src/main.py
```

Também é possível definir as variáveis no terminal, que têm prioridade sobre o `.env`:

```powershell
$env:DB_HOST="localhost"
$env:DB_PORT="3306"
$env:DB_USER="root"
$env:DB_PASSWORD="sua_senha"
$env:DB_NAME="achados_e_perdidos"
```

Os mesmos nomes estão em `.env.example`. O arquivo `.env` real é ignorado pelo Git, então a senha não vai para o repositório. Sem credenciais válidas, o app abre normalmente, mas os botões que usam o banco avisam que não foi possível conectar.

## Onde está cada coisa

- `src/main.py` — abre o app e monta o menu.
- `src/pages/` — telas de usuários, objetos, registros, reivindicações, cadastros auxiliares e consultas, já conectadas ao MySQL.
- `src/models/`, `src/services/`, `src/repositories/` e `src/database/` — camada de dados (tela → serviço → repositório → SQL).
- `sql/` — schema, dados de teste, imagens e arquivos reservados a views/procedures/triggers.

O CRUD está implementado para usuários, funcionários, objetos, registros, reivindicações, devoluções e cadastros auxiliares. `Atendimento` é gravado pela análise e `HistoricoStatus` é consultado; a escrita automática do histórico depende do trigger do grupo.

## Uso de IA

A preencher pelo grupo.


## Equipe

Maria Eduarda Vidal Macedo de Brito · Pablo Rafael Nunes Oliveria · Renan de Almeida Freire

**UnB · CIC0097 · 2026.2**
