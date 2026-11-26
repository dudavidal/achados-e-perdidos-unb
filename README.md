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

## Onde está cada coisa

- `src/main.py` — abre o app e monta o menu.
- `src/pages/` — telas de usuários, objetos, registros, reivindicações, cadastros auxiliares e consultas.
- `sql/` — schema, views, procedures, triggers e dados do banco.
- `src/database/`, `src/models/`, `src/repositories/` e `src/services/` — camada de dados.

## Equipe

Maria Eduarda Vidal Macedo de Brito · Pablo Rafael Nunes Oliveria · Renan de Almeida Freire

**UnB · CIC0097 · 2026.2**
