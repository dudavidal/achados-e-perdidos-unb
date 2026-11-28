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

Crie o banco no MySQL e rode o script `sql/01_schema.sql`. O nome padrão usado pelo app é `achados_e_perdidos`.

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
- `src/pages/` — telas de usuários, objetos, registros, reivindicações, cadastros auxiliares e consultas.
- `src/models/`, `src/services/`, `src/repositories/` e `src/database/` — camada de dados.
- `sql/` — schema, views, procedures, triggers e dados do banco.

O CRUD de **Usuário** está implementado e serve de modelo para as outras entidades. Os demais formulários seguem apenas visuais por enquanto.

## Uso de IA

A IA ajudou a organizar a interface e a escrever a camada de persistência (modelos e repositórios), conferindo nomes, tipos e chaves estrangeiras com o `sql/01_schema.sql`. O SQL, as regras de negócio e a validação final foram revisados pelo grupo.

## Equipe

Maria Eduarda Vidal Macedo de Brito · Pablo Rafael Nunes Oliveria · Renan de Almeida Freire

**UnB · CIC0097 · 2026.2**
