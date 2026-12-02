# Comprovantes de devolução

Esta pasta guarda **somente os comprovantes de devolução**. As fotos dos objetos continuam em `sql/anexos/`.

O script `sql/06_inserir_anexos.py` lê estes arquivos e grava os bytes na tabela `Anexo` com:

```text
id_objeto    = NULL
id_devolucao = ID da devolução
arquivo      = conteúdo binário do arquivo
```

## Arquivos esperados

| Arquivo | Devolução | Reivindicação | Objeto |
|---|---:|---:|---|
| `comprovante_devolucao_1.jpg` | 1 | 1 | Mochila preta |
| `comprovante_devolucao_2.jpg` | 2 | 2 | Celular preto |
| `comprovante_devolucao_3.jpg` | 3 | 3 | Fone de ouvido sem fio |

As devoluções 1, 2 e 3 já existem na carga de `sql/05_dados.sql`.

## Como usar

1. Salve as três imagens nesta pasta com os nomes exatos da tabela.
2. Na raiz do projeto, rode:

```bash
python sql/06_inserir_anexos.py
```

Arquivos ausentes são ignorados. Rodar o script de novo atualiza o conteúdo dos anexos já existentes, sem duplicar.
