# Achados e Perdidos UnB

Um sistema para registrar objetos perdidos e encontrados na UnB. É um projeto da disciplina de Banco de Dados (CIC0097), desenvolvido para estudar modelagem, persistência e operações com banco de dados.

A interface abre diretamente, sem necessidade de login.

## Pré-requisitos

- Python 3.10 ou superior;
- MySQL Server 8.0 ou Docker Desktop;
- MySQL Workbench (opcional);
- Git.

## 1. Configuração do ambiente

Abra o PowerShell na pasta raiz do projeto e execute:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Caso o Windows bloqueie a ativação do ambiente virtual, execute:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

Em seguida, tente ativar novamente.

## 2. Configuração do banco de dados

O banco pode ser executado de duas formas: utilizando o MySQL instalado diretamente no computador ou utilizando um container Docker.

Escolha apenas uma das opções abaixo.

### Opção A — MySQL local

Instale o [MySQL Community Server](https://dev.mysql.com/downloads/mysql/) e configure uma senha para o usuário `root`.

No PowerShell, execute:

```powershell
mysql -u root -p --default-character-set=utf8mb4
```

Caso o comando `mysql` não seja reconhecido, utilize o caminho completo do executável:

```powershell
& "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p --default-character-set=utf8mb4
```

O caminho pode variar conforme a instalação.

Digite a senha configurada durante a instalação.

Quando aparecer `mysql>`, execute:

```sql
CREATE DATABASE IF NOT EXISTS achados_e_perdidos
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE achados_e_perdidos;
```

Considerando que o terminal foi aberto na pasta raiz do projeto, execute os scripts:

```sql
SOURCE sql/01_schema.sql
SOURCE sql/05_dados.sql
```

Verifique se as tabelas foram criadas:

```sql
SHOW TABLES;
```

Saia do MySQL:

```sql
exit;
```

### Opção B — MySQL pelo Docker

Instale o [Docker Desktop](https://www.docker.com/products/docker-desktop/) e mantenha-o em execução.

No PowerShell, crie o container:

```powershell
docker run --name mysql-sipa -e MYSQL_ROOT_PASSWORD=sua_senha -p 3306:3306 -v mysql-sipa-data:/var/lib/mysql -d mysql:8.0
```

Substitua `sua_senha` pela senha desejada.

Verifique se o container está em execução:

```powershell
docker ps
```

Aguarde a inicialização do MySQL e copie os scripts para o container:

```powershell
docker cp ./sql mysql-sipa:/sql
```

Acesse o MySQL:

```powershell
docker exec -it mysql-sipa mysql -u root -p --default-character-set=utf8mb4
```

Digite a senha configurada anteriormente.

Dentro do terminal MySQL, execute:

```sql
CREATE DATABASE IF NOT EXISTS achados_e_perdidos
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE achados_e_perdidos;
```

Crie as tabelas e insira os dados:

```sql
SOURCE /sql/01_schema.sql
SOURCE /sql/05_dados.sql
```

Verifique as tabelas:

```sql
SHOW TABLES;
```

Saia do MySQL:

```sql
exit;
```

Caso o container já tenha sido criado anteriormente, basta iniciá-lo:

```powershell
docker start mysql-sipa
```

### Views, Procedures e Triggers

Os arquivos abaixo estão reservados aos objetos adicionais do banco:

- `sql/02_views.sql`
- `sql/03_procedures.sql`
- `sql/04_triggers.sql`

Após sua implementação, deverão ser executados no MySQL utilizando o comando `SOURCE`, conforme a opção de instalação escolhida.

## 3. Configuração da conexão

Na pasta raiz do projeto, copie o arquivo `.env.example` para `.env`:

```powershell
Copy-Item .env.example .env
```

Caso o arquivo `.env` já exista, não é necessário copiá-lo novamente.

Abra o arquivo `.env` e preencha as credenciais:

```ini
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=sua_senha
DB_NAME=achados_e_perdidos
```

Substitua `sua_senha` pela senha utilizada na configuração do MySQL.

O projeto carrega automaticamente o arquivo `.env` utilizando a biblioteca `python-dotenv`.

O arquivo `.env` é ignorado pelo Git, evitando o compartilhamento das credenciais no repositório.

Também é possível definir as variáveis diretamente no PowerShell:

```powershell
$env:DB_HOST="localhost"
$env:DB_PORT="3306"
$env:DB_USER="root"
$env:DB_PASSWORD="sua_senha"
$env:DB_NAME="achados_e_perdidos"
```

As variáveis definidas no terminal têm prioridade sobre o arquivo `.env`.

## 4. Inserção das imagens

Com o banco de dados em execução, o ambiente virtual ativo e o arquivo `.env` configurado, execute no PowerShell:

```powershell
python sql/06_inserir_anexos.py
```

O script insere as imagens disponíveis na pasta `sql/anexos/` como dados binários na tabela `Anexo`.

Para verificar as imagens armazenadas, execute no MySQL:

```sql
SELECT id_anexo, nome_arquivo,
       OCTET_LENGTH(arquivo) AS tamanho_bytes
FROM Anexo;
```

Os scripts de criação das tabelas, população do banco e inserção das imagens devem ser executados na configuração inicial, evitando a duplicação dos registros.

## 5. Executar o sistema

No PowerShell, com o ambiente virtual ativo, execute:

```powershell
streamlit run src/main.py
```

Acesse o endereço apresentado no terminal, normalmente:

http://localhost:8501

Para encerrar a aplicação, pressione `Ctrl+C`.

### Execuções posteriores

Após realizar a configuração inicial, não é necessário recriar o banco de dados.

Se estiver utilizando Docker:

```powershell
docker start mysql-sipa
.\.venv\Scripts\Activate.ps1
streamlit run src/main.py
```

Se estiver utilizando MySQL local, certifique-se de que o serviço MySQL está em execução:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run src/main.py
```

## Onde está cada coisa

- `src/main.py` — abre o app e monta o menu.
- `src/pages/` — telas de usuários, objetos, registros, reivindicações, cadastros auxiliares e consultas, já conectadas ao MySQL.
- `src/ui.py` e `src/ui_crud.py` — componentes visuais e o padrão de CRUD (pesquisa, filtros, tabela selecionável, cadastro/edição em diálogo e exclusão com confirmação).
- `src/models/`, `src/services/`, `src/repositories/` e `src/database/` — camada de dados (tela → serviço → repositório → SQL).
- `sql/` — schema, dados de teste, imagens e arquivos reservados a views/procedures/triggers.

O CRUD está implementado para usuários, funcionários, objetos, registros, reivindicações, devoluções e cadastros auxiliares. As telas mostram nomes e descrições nos seletores; as chaves primárias ficam apenas no estado interno. `Atendimento` é gravado pela análise e `HistoricoStatus` é consultado; a escrita automática do histórico depende do trigger do grupo.

## Uso de IA

A preencher pelo grupo.

## Equipe

Maria Eduarda Vidal Macedo de Brito · Pablo Rafael Nunes Oliveria · Renan de Almeida Freire

**UnB · CIC0097 · 2026.2**
