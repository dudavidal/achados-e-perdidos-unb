# Fotografias dos objetos

Coloque aqui as imagens que serão anexadas ao banco. O conteúdo do arquivo é gravado como binário na coluna `LONGBLOB` da tabela `Anexo` pelo script `sql/06_inserir_anexos.py`.

## Arquivos esperados

| Arquivo | Objeto | ID |
|---|---|---:|
| `mochila_preta.jpg` | Mochila preta | 1 |
| `celular_preto.jpg` | Celular preto | 2 |
| `fone_bluetooth.jpg` | Fone de ouvido sem fio | 3 |
| `garrafa_azul.jpg` | Garrafa térmica azul | 4 |
| `guarda_chuva_preto.jpg` | Guarda-chuva preto | 5 |
| `oculos_grau.jpg` | Óculos de grau | 6 |
| `estojo_escolar.jpg` | Estojo escolar | 7 |
| `calculadora_cientifica.jpg` | Calculadora científica | 8 |
| `chaves_residenciais.jpg` | Chaves residenciais | 9 |
| `casaco_cinza.jpg` | Casaco cinza | 10 |
| `carteira_marrom.jpg` | Carteira marrom | 11 |
| `carregador_usb_c.jpg` | Carregador USB-C | 12 |
| `notebook_prata.jpg` | Notebook prata | 13 |
| `relogio_pulso.jpg` | Relógio de pulso | 14 |
| `livro_programacao.jpg` | Livro de programação | 15 |

## Como usar

1. Rode `sql/01_schema.sql` e `sql/05_dados.sql` no MySQL.
2. Coloque as fotos nesta pasta com os nomes exatos da tabela.
3. Configure `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD` e `DB_NAME`.
4. Execute, na raiz do projeto:

```bash
python sql/06_inserir_anexos.py
```

Arquivos que ainda não existem são ignorados e listados no final. Rodar o script de novo não duplica anexos: ele atualiza o conteúdo dos já existentes.

O banco armazena os bytes do arquivo, não o caminho. O `05_dados.sql` funciona sem nenhuma imagem.
