# Achados e Perdidos UnB

## Sobre o projeto

O **Achados e Perdidos UnB** é um sistema de gerenciamento de achados e perdidos da Universidade de Brasília (UnB), desenvolvido para a disciplina de Banco de Dados (CIC0097), no semestre 2026.2.

O objetivo é centralizar os registros de objetos perdidos e encontrados nos campi da universidade, facilitando a localização, a reivindicação e a devolução de pertences.

## Funcionalidades previstas

-   Cadastro e gerenciamento de usuários;
-   Registro de objetos perdidos e encontrados;
-   Consulta de objetos e postos de coleta;
-   Registro de reivindicações e atendimentos;
-   Gerenciamento de devoluções;
-   Histórico de alterações de status;
-   Armazenamento de imagens e documentos.

## Tecnologias 

- Python
- Streamlit — Streamlit is an open-source Python framework for building interactive data apps, dashboards, and AI tools without writing separate frontend or API code.

## Arquitetura

O sistema adota uma arquitetura em camadas, separando a interface gráfica, as regras de negócio e a persistência dos dados.

``` text
Interface gráfica → Services → Repositories → MySQL
```

## Estrutura do projeto

``` text
achados-e-perdidos-unb/
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
├── docs/
│   ├── relatorio_final.pdf
│   ├── der.png
│   ├── modelo_relacional.png
│   ├── camada_persistencia.png
│   └── uso_de_ia.md
├── sql/
│   ├── 01_schema.sql
│   ├── 02_views.sql
│   ├── 03_procedures.sql
│   ├── 04_triggers.sql
│   └── 05_dados.sql
└── src/
    ├── main.py
    ├── database/
    ├── models/
    ├── repositories/
    ├── services/
    └── pages/
```

## Banco de dados

O modelo proposto possui 13 entidades: Usuario, Local, PostoColeta, Funcionario, Categoria, Objeto, RegistroEncontro, RegistroPerda, Reivindicacao, Atendimento, Devolucao, HistoricoStatus e Anexo.

### Requisitos de implementação

-   Operações CRUD;
-   Chaves primárias e estrangeiras;
-   Geração automática de chaves primárias;
-   Restrições de integridade referencial;
-   Operações envolvendo tabelas relacionadas;
-   Views, procedures e triggers;
-   Armazenamento de dados binários (BLOB).

## Instalação e execução

```bash
pip install -r requirements.txt
streamlit run src/main.py
```

Para testar as áreas restritas sem banco de dados, ative o modo de desenvolvimento
isolado (desabilitado por padrão):

```bash
# Windows (PowerShell)
$env:SIPA_DEV_MODE = "1"
streamlit run src/main.py
```

Depois, expanda **Modo desenvolvimento (isolado)** na barra lateral, escolha um usuário
e clique em **Ativar sessão**. O login real continua retornando "banco de dados ainda não
integrado" até a integração da persistência.

## Documentação

A pasta `docs/` reúne o relatório, os modelos de dados, o diagrama de persistência e a declaração de uso de inteligência artificial.

## Equipe

Maria Eduarda Vidal Macedo de Brito 
Pablo Rafael Nunes Oliveria 
Renan de AlmeidaFreire

## Contexto acadêmico

-   **Instituição:** Universidade de Brasília (UnB)
-   **Departamento:** Ciência da Computação
-   **Disciplina:** Banco de Dados --- CIC0097
-   **Semestre:** 2026.2

## Uso de inteligência artificial


------------------------------------------------------------------------


