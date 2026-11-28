"""Funções de validação e de erro usadas por todos os services.

Segue o mesmo jeito do usuario_service: erros de preenchimento viram ValueError
(a tela mostra como st.warning) e erros do banco viram uma mensagem legível.
"""


def texto(dados, campo):
    """Pega um campo do dicionário como texto, sem espaços nas pontas."""
    return str(dados.get(campo) or "").strip()


def validar_id(valor, rotulo="ID"):
    """Converte o ID digitado em inteiro positivo ou levanta ValueError."""
    valor = str(valor or "").strip()
    if not valor.isdigit() or int(valor) <= 0:
        raise ValueError(f"Informe um {rotulo} numérico válido.")
    return int(valor)


def obrigatorio(valor, rotulo, tamanho_maximo):
    """Exige o campo preenchido e dentro do tamanho da coluna no schema."""
    if not valor:
        raise ValueError(f"Preencha o campo {rotulo}.")
    if len(valor) > tamanho_maximo:
        raise ValueError(f"{rotulo} deve ter no máximo {tamanho_maximo} caracteres.")
    return valor


def opcional(valor, rotulo, tamanho_maximo):
    """Campo que pode ficar vazio. Vazio vira None (NULL no banco)."""
    if valor and len(valor) > tamanho_maximo:
        raise ValueError(f"{rotulo} deve ter no máximo {tamanho_maximo} caracteres.")
    return valor or None


def exigir(resultado, mensagem):
    """Transforma "não encontrado" (None/False do repositório) em aviso para a tela."""
    if not resultado:
        raise ValueError(mensagem)
    return resultado


def salvar_alteracao(repositorio, registro, id_registro, mensagem):
    """Chama repositorio.atualizar() e confere se o registro existe.

    O MySQL só conta as linhas que MUDARAM: salvar sem alterar nada faz o
    atualizar() devolver False mesmo com o ID existindo. Por isso, quando vem
    False, confere com buscar_por_id() antes de dizer que não encontrou.
    """
    atualizado = repositorio.atualizar(registro) or repositorio.buscar_por_id(id_registro)
    return exigir(atualizado, mensagem)


def a_partir_de(valor, data_inicial):
    """True se a data/hora `valor` for do dia `data_inicial` em diante.

    Compara pelo texto "AAAA-MM-DD", que funciona tanto com datetime quanto
    com date. Sem data_inicial, aceita tudo.
    """
    if not data_inicial:
        return True
    return str(valor)[:10] >= data_inicial.isoformat()


def mensagem_erro_banco(erro):
    """Traduz os erros de integridade mais comuns do MySQL.

    Os códigos (errno) são do próprio MySQL:
    - 1062: valor repetido numa coluna UNIQUE;
    - 1451: tentativa de excluir/alterar um registro usado por outra tabela (FK RESTRICT);
    - 1452: FK apontando para um ID que não existe.
    Qualquer outro erro é mostrado como veio do banco.
    """
    codigo = getattr(erro, "errno", None)
    if codigo == 1062:
        return "Já existe um registro com esse valor (campo único)."
    if codigo == 1451:
        return "Este registro está sendo usado em outra tabela e não pode ser excluído."
    if codigo == 1452:
        return "Um dos IDs informados não existe no banco."
    return str(erro)
