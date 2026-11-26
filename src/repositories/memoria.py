"""Repositories provisórios em memória.

Não são a persistência definitiva e não executam SQL. Os dados servem apenas para
testar as interfaces enquanto a camada de banco é desenvolvida pelos integrantes.
"""

from copy import deepcopy
from datetime import datetime
from typing import Any

_TABELAS = [
    "Usuario",
    "Local",
    "PostoColeta",
    "Funcionario",
    "Categoria",
    "Objeto",
    "RegistroEncontro",
    "RegistroPerda",
    "Reivindicacao",
    "Atendimento",
    "Devolucao",
    "Anexo",
    "HistoricoStatus",
]

_BANCO: dict[str, list[dict[str, Any]]] = {tabela: [] for tabela in _TABELAS}
_SEQUENCIA: dict[str, int] = {tabela: 0 for tabela in _TABELAS}


def _agora() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _novo_id(tabela: str) -> int:
    _SEQUENCIA[tabela] += 1
    return _SEQUENCIA[tabela]


def _inserir(tabela: str, dados: dict[str, Any]) -> dict[str, Any]:
    linha = deepcopy(dados)
    linha[f"id_{_ID[tabela]}"] = _novo_id(tabela)
    _BANCO[tabela].append(linha)
    return deepcopy(linha)


_ID = {
    "Usuario": "usuario",
    "Local": "local",
    "PostoColeta": "posto",
    "Funcionario": "funcionario",
    "Categoria": "categoria",
    "Objeto": "objeto",
    "RegistroEncontro": "registro",
    "RegistroPerda": "perda",
    "Reivindicacao": "reivindicacao",
    "Atendimento": "atendimento",
    "Devolucao": "devolucao",
    "Anexo": "anexo",
    "HistoricoStatus": "historico",
}


def _semear() -> None:
    for dados in [
        {
            "cpf": "00000000001",
            "nome": "Ana Souza",
            "email": "ana@unb.br",
            "telefone": "61 99999-0001",
            "tipo_usuario": "Aluno",
        },
        {
            "cpf": "00000000002",
            "nome": "Carlos Lima",
            "email": "carlos@unb.br",
            "telefone": "61 99999-0002",
            "tipo_usuario": "Funcionário",
        },
        {
            "cpf": None,
            "nome": "Visitante Teste",
            "email": "visitante@exemplo.com",
            "telefone": None,
            "tipo_usuario": "Visitante",
        },
    ]:
        _inserir("Usuario", dados)

    for dados in [
        {
            "campus": "Planalto",
            "bloco_predio": "ICC",
            "ponto_referencia": "Próximo à biblioteca central",
        },
        {
            "campus": "Ceilândia",
            "bloco_predio": "Bloco A",
            "ponto_referencia": "Em frente à portaria",
        },
    ]:
        _inserir("Local", dados)

    for dados in [
        {
            "id_local": 1,
            "nome_posto": "Posto de coleta do ICC",
            "horario_funcionamento": "Seg a sex, 08h às 18h",
            "telefone": "61 3305-1000",
        },
        {
            "id_local": 2,
            "nome_posto": "Posto de coleta da Ceilândia",
            "horario_funcionamento": "Seg a sex, 09h às 17h",
            "telefone": "61 3305-2000",
        },
    ]:
        _inserir("PostoColeta", dados)

    _inserir(
        "Funcionario",
        {
            "id_usuario": 2,
            "id_posto": 1,
            "matricula_servidor": "123456",
            "cargo": "Atendente",
        },
    )

    for nome, descricao in [
        ("Eletrônicos", "Celulares, tablets e acessórios"),
        ("Documentos", "RG, CPF, carteiras e papéis"),
        ("Chaves", "Chaveiros e chaves"),
        ("Livros", "Livros e cadernos"),
    ]:
        _inserir("Categoria", {"nome_categoria": nome, "descricao": descricao})

    for dados in [
        {
            "id_categoria": 1,
            "titulo": "Celular preto",
            "descricao": "Aparelho encontrado near ao ICC",
            "marca": "Samsung",
            "cor": "Preto",
            "status": "Encontrado",
            "data_cadastro": _agora(),
        },
        {
            "id_categoria": 2,
            "titulo": "Caderneta azul",
            "descricao": "Caderneta com anotações",
            "marca": None,
            "cor": "Azul",
            "status": "Registrado",
            "data_cadastro": _agora(),
        },
        {
            "id_categoria": 3,
            "titulo": "Chaveiro UnB",
            "descricao": "Chaveiro com pingente verde",
            "marca": None,
            "cor": "Verde",
            "status": "Registrado",
            "data_cadastro": _agora(),
        },
    ]:
        _inserir("Objeto", dados)

    _inserir(
        "RegistroEncontro",
        {
            "id_objeto": 1,
            "id_usuario_encontrou": None,
            "id_posto": 1,
            "id_funcionario_recebeu": 1,
            "data_hora_entrega": _agora(),
            "local_exato_encontrado": "Corredor do ICC",
            "status": "Encontrado",
        },
    )
    _inserir(
        "RegistroPerda",
        {
            "id_objeto": 2,
            "id_usuario": 1,
            "id_local": 1,
            "data_perda": _agora(),
            "descricao": "Perdi na biblioteca",
            "data_registro": _agora(),
            "status": "Ativo",
        },
    )
    _inserir(
        "Reivindicacao",
        {
            "id_registro": 1,
            "id_usuario_reclamante": 1,
            "id_perda": 1,
            "data_solicitacao": _agora(),
            "descricao_comprovacao": "Foto da capa da caderneta",
            "status_analise": "Pendente",
        },
    )


_semear()


def _copia(linha: dict[str, Any] | None) -> dict[str, Any] | None:
    return deepcopy(linha) if linha is not None else None


def _busca(tabela: str, id_coluna: str, valor: int) -> dict[str, Any] | None:
    return next((r for r in _BANCO[tabela] if r[id_coluna] == valor), None)


def listar_usuarios() -> list[dict[str, Any]]:
    return deepcopy(_BANCO["Usuario"])


def criar_usuario(dados: dict[str, Any]) -> dict[str, Any]:
    email = str(dados.get("email", "")).strip().lower()
    nome = str(dados.get("nome", "")).strip()
    if not nome or not email:
        raise ValueError("Informe nome e e-mail.")
    if any(u["email"].lower() == email for u in _BANCO["Usuario"]):
        raise ValueError("Já existe usuário com este e-mail.")
    cpf = str(dados.get("cpf") or "").strip() or None
    if cpf and any(u["cpf"] == cpf for u in _BANCO["Usuario"]):
        raise ValueError("Já existe usuário com este CPF.")
    return _inserir(
        "Usuario",
        {
            "cpf": cpf,
            "nome": nome,
            "email": email,
            "telefone": str(dados.get("telefone") or "").strip() or None,
            "tipo_usuario": str(dados.get("tipo_usuario") or "Aluno").strip(),
        },
    )


def buscar_usuario(id_usuario: int) -> dict[str, Any] | None:
    return _copia(_busca("Usuario", "id_usuario", id_usuario))


def buscar_usuario_por_email(email: str) -> dict[str, Any] | None:
    alvo = str(email).strip().lower()
    return _copia(
        next((u for u in _BANCO["Usuario"] if u["email"].lower() == alvo), None)
    )


def listar_funcionarios() -> list[dict[str, Any]]:
    return deepcopy(_BANCO["Funcionario"])


def criar_funcionario(dados: dict[str, Any]) -> dict[str, Any]:
    id_usuario = int(dados["id_usuario"])
    if not _busca("Usuario", "id_usuario", id_usuario):
        raise ValueError("Usuário inexistente.")
    if any(f["id_usuario"] == id_usuario for f in _BANCO["Funcionario"]):
        raise ValueError("Este usuário já está vinculado como funcionário.")
    if not _busca("PostoColeta", "id_posto", int(dados["id_posto"])):
        raise ValueError("Posto de coleta inexistente.")
    matricula = str(dados.get("matricula_servidor", "")).strip()
    if not matricula:
        raise ValueError("Informe a matrícula do servidor.")
    if any(f["matricula_servidor"] == matricula for f in _BANCO["Funcionario"]):
        raise ValueError("Já existe funcionário com esta matrícula.")
    return _inserir(
        "Funcionario",
        {
            "id_usuario": id_usuario,
            "id_posto": int(dados["id_posto"]),
            "matricula_servidor": matricula,
            "cargo": str(dados.get("cargo") or "").strip() or "Atendente",
        },
    )


def listar_funcionarios_detalhados() -> list[dict[str, Any]]:
    itens = []
    for funcionario in _BANCO["Funcionario"]:
        linha = deepcopy(funcionario)
        usuario = _busca("Usuario", "id_usuario", funcionario["id_usuario"])
        posto = _busca("PostoColeta", "id_posto", funcionario["id_posto"])
        linha["nome"] = usuario["nome"] if usuario else "—"
        linha["posto"] = posto["nome_posto"] if posto else "—"
        itens.append(linha)
    return itens


def buscar_funcionario(id_funcionario: int) -> dict[str, Any] | None:
    return _copia(_busca("Funcionario", "id_funcionario", id_funcionario))


def buscar_funcionario_por_usuario(id_usuario: int) -> dict[str, Any] | None:
    return _copia(
        next(
            (f for f in _BANCO["Funcionario"] if f["id_usuario"] == id_usuario),
            None,
        )
    )


def listar_locais() -> list[dict[str, Any]]:
    return deepcopy(_BANCO["Local"])


def listar_postos() -> list[dict[str, Any]]:
    postos = []
    for posto in _BANCO["PostoColeta"]:
        linha = deepcopy(posto)
        local = _busca("Local", "id_local", posto["id_local"])
        linha["campus"] = local["campus"] if local else "—"
        linha["bloco_predio"] = local["bloco_predio"] if local else "—"
        linha["ponto_referencia"] = local["ponto_referencia"] if local else None
        postos.append(linha)
    return postos


def listar_categorias() -> list[dict[str, Any]]:
    return deepcopy(_BANCO["Categoria"])


def buscar_objeto(id_objeto: int) -> dict[str, Any] | None:
    return _copia(_busca("Objeto", "id_objeto", id_objeto))


def criar_objeto(dados: dict[str, Any]) -> dict[str, Any]:
    if not _busca("Categoria", "id_categoria", int(dados["id_categoria"])):
        raise ValueError("Categoria inexistente.")
    if not str(dados.get("titulo", "")).strip():
        raise ValueError("Informe o título do objeto.")
    linha = {
        "id_categoria": int(dados["id_categoria"]),
        "titulo": str(dados["titulo"]).strip(),
        "descricao": dados.get("descricao") or None,
        "marca": dados.get("marca") or None,
        "cor": dados.get("cor") or None,
        "status": dados.get("status") or "Registrado",
        "data_cadastro": _agora(),
    }
    return _inserir("Objeto", linha)


def atualizar_objeto(id_objeto: int, dados: dict[str, Any]) -> dict[str, Any]:
    objeto = _busca("Objeto", "id_objeto", int(id_objeto))
    if not objeto:
        raise ValueError("Objeto inexistente.")
    titulo = str(dados.get("titulo", "")).strip()
    if not titulo:
        raise ValueError("Informe o título do objeto.")
    if not _busca("Categoria", "id_categoria", int(dados["id_categoria"])):
        raise ValueError("Categoria inexistente.")

    objeto["id_categoria"] = int(dados["id_categoria"])
    objeto["titulo"] = titulo
    objeto["descricao"] = dados.get("descricao") or None
    objeto["marca"] = dados.get("marca") or None
    objeto["cor"] = dados.get("cor") or None
    if dados.get("status"):
        objeto["status"] = str(dados["status"])
    return deepcopy(objeto)


def pode_excluir_objeto(id_objeto: int) -> bool:
    """Respeita os RESTRICT de RegistroEncontro, RegistroPerda e Anexo."""
    return not (
        _objeto_ja_vinculado(int(id_objeto))
        or any(a["id_objeto"] == int(id_objeto) for a in _BANCO["Anexo"])
    )


def excluir_objeto(id_objeto: int) -> None:
    objeto = _busca("Objeto", "id_objeto", int(id_objeto))
    if not objeto:
        raise ValueError("Objeto inexistente.")
    if not pode_excluir_objeto(id_objeto):
        raise ValueError(
            "Não é possível excluir: o objeto possui registro ou anexo vinculado."
        )
    _BANCO["Objeto"].remove(objeto)


def listar_objetos(filtros: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    filtros = filtros or {}
    termo = str(filtros.get("termo", "")).strip().lower()
    categoria = filtros.get("id_categoria")
    status = filtros.get("status")

    objetos = []
    for objeto in _BANCO["Objeto"]:
        categoria_obj = _busca(
            "Categoria", "id_categoria", objeto["id_categoria"]
        )
        if termo and termo not in objeto["titulo"].lower():
            continue
        if categoria and objeto["id_categoria"] != int(categoria):
            continue
        if status and objeto["status"] != status:
            continue
        linha = deepcopy(objeto)
        linha["categoria"] = (
            categoria_obj["nome_categoria"] if categoria_obj else "—"
        )
        objetos.append(linha)
    return objetos


def _objeto_ja_vinculado(id_objeto: int) -> bool:
    return any(
        r["id_objeto"] == id_objeto
        for tabela in ("RegistroEncontro", "RegistroPerda")
        for r in _BANCO[tabela]
    )


def criar_registro_encontro(dados: dict[str, Any]) -> dict[str, Any]:
    id_objeto = int(dados["id_objeto"])
    if _objeto_ja_vinculado(id_objeto):
        raise ValueError("Este objeto já possui outro registro de encontro ou perda.")
    if not _busca("PostoColeta", "id_posto", int(dados["id_posto"])):
        raise ValueError("Posto de coleta inexistente.")
    if not _busca(
        "Funcionario", "id_funcionario", int(dados["id_funcionario_recebeu"])
    ):
        raise ValueError("Informe o funcionário que recebeu o objeto.")
    id_usuario = dados.get("id_usuario_encontrou")
    if id_usuario and not _busca("Usuario", "id_usuario", int(id_usuario)):
        raise ValueError("Usuário informado no encontro é inexistente.")

    linha = {
        "id_objeto": id_objeto,
        "id_usuario_encontrou": int(id_usuario) if id_usuario else None,
        "id_posto": int(dados["id_posto"]),
        "id_funcionario_recebeu": int(dados["id_funcionario_recebeu"]),
        "data_hora_entrega": _agora(),
        "local_exato_encontrado": dados.get("local_exato_encontrado") or None,
        "status": "Registrado",
    }
    registro = _inserir("RegistroEncontro", linha)
    registrar_historico(
        registro["id_registro"],
        dados["id_funcionario_recebeu"],
        "Sem status",
        "Registrado",
    )
    return registro


def criar_registro_perda(dados: dict[str, Any]) -> dict[str, Any]:
    id_objeto = int(dados["id_objeto"])
    if _objeto_ja_vinculado(id_objeto):
        raise ValueError("Este objeto já possui outro registro de encontro ou perda.")
    if not _busca("Usuario", "id_usuario", int(dados["id_usuario"])):
        raise ValueError("Usuário inexistente.")
    if not _busca("Local", "id_local", int(dados["id_local"])):
        raise ValueError("Local inexistente.")
    if not dados.get("data_perda"):
        raise ValueError("Informe a data da perda.")

    linha = {
        "id_objeto": id_objeto,
        "id_usuario": int(dados["id_usuario"]),
        "id_local": int(dados["id_local"]),
        "data_perda": str(dados["data_perda"]),
        "descricao": dados.get("descricao") or None,
        "data_registro": _agora(),
        "status": "Ativo",
    }
    return _inserir("RegistroPerda", linha)


def listar_registros_encontro() -> list[dict[str, Any]]:
    itens = []
    for registro in _BANCO["RegistroEncontro"]:
        linha = deepcopy(registro)
        objeto = _busca("Objeto", "id_objeto", registro["id_objeto"])
        posto = _busca("PostoColeta", "id_posto", registro["id_posto"])
        funcionario = _busca(
            "Funcionario", "id_funcionario", registro["id_funcionario_recebeu"]
        )
        encontrou = _busca(
            "Usuario", "id_usuario", registro["id_usuario_encontrou"]
        ) if registro["id_usuario_encontrou"] else None
        linha["objeto"] = objeto["titulo"] if objeto else "—"
        linha["posto"] = posto["nome_posto"] if posto else "—"
        linha["recebeu"] = (
            _busca("Usuario", "id_usuario", funcionario["id_usuario"])["nome"]
            if funcionario
            else "—"
        )
        linha["encontrou"] = encontrou["nome"] if encontrou else "Anônimo"
        itens.append(linha)
    return itens


def buscar_registro_encontro(id_registro: int) -> dict[str, Any] | None:
    return _copia(_busca("RegistroEncontro", "id_registro", id_registro))


def listar_registros_perda() -> list[dict[str, Any]]:
    itens = []
    for perda in _BANCO["RegistroPerda"]:
        linha = deepcopy(perda)
        objeto = _busca("Objeto", "id_objeto", perda["id_objeto"])
        local = _busca("Local", "id_local", perda["id_local"])
        usuario = _busca("Usuario", "id_usuario", perda["id_usuario"])
        linha["objeto"] = objeto["titulo"] if objeto else "—"
        linha["local"] = (
            f"{local['campus']} — {local['bloco_predio']}" if local else "—"
        )
        linha["usuario"] = usuario["nome"] if usuario else "—"
        itens.append(linha)
    return itens


def criar_reivindicacao(dados: dict[str, Any]) -> dict[str, Any]:
    if not _busca("RegistroEncontro", "id_registro", int(dados["id_registro"])):
        raise ValueError("Registro de encontro inexistente.")
    if not _busca("Usuario", "id_usuario", int(dados["id_usuario_reclamante"])):
        raise ValueError("Usuário reclamante inexistente.")
    comprovacao = str(dados.get("descricao_comprovacao", "")).strip()
    if not comprovacao:
        raise ValueError("Descreva a comprovação da propriedade.")

    id_perda = dados.get("id_perda")
    if id_perda and not _busca("RegistroPerda", "id_perda", int(id_perda)):
        raise ValueError("Registro de perda inexistente.")

    linha = {
        "id_registro": int(dados["id_registro"]),
        "id_usuario_reclamante": int(dados["id_usuario_reclamante"]),
        "id_perda": int(id_perda) if id_perda else None,
        "data_solicitacao": _agora(),
        "descricao_comprovacao": comprovacao,
        "status_analise": "Pendente",
    }
    return _inserir("Reivindicacao", linha)


def buscar_reivindicacao(id_reivindicacao: int) -> dict[str, Any] | None:
    return _copia(
        _busca("Reivindicacao", "id_reivindicacao", id_reivindicacao)
    )


def listar_reivindicacoes(
    filtros: dict[str, Any] | None = None
) -> list[dict[str, Any]]:
    filtros = filtros or {}
    status = filtros.get("status_analise")
    itens = []
    for reiv in _BANCO["Reivindicacao"]:
        if status and reiv["status_analise"] != status:
            continue
        registro = _busca(
            "RegistroEncontro", "id_registro", reiv["id_registro"]
        )
        objeto = (
            _busca("Objeto", "id_objeto", registro["id_objeto"])
            if registro
            else None
        )
        usuario = _busca(
            "Usuario", "id_usuario", reiv["id_usuario_reclamante"]
        )
        linha = deepcopy(reiv)
        linha["objeto"] = objeto["titulo"] if objeto else "—"
        linha["reclamante"] = usuario["nome"] if usuario else "—"
        itens.append(linha)
    return itens


def registrar_historico(
    id_registro: int,
    id_funcionario: int | None,
    status_anterior: str,
    status_novo: str,
) -> dict[str, Any]:
    return _inserir(
        "HistoricoStatus",
        {
            "id_registro": int(id_registro),
            "id_funcionario": int(id_funcionario) if id_funcionario else None,
            "status_anterior": status_anterior,
            "status_novo": status_novo,
            "data_alteracao": _agora(),
        },
    )


def listar_historico(id_registro: int) -> list[dict[str, Any]]:
    return deepcopy(
        [h for h in _BANCO["HistoricoStatus"] if h["id_registro"] == id_registro]
    )


def decidir_reivindicacao(
    id_reivindicacao: int,
    aprovado: bool,
    id_funcionario: int,
    observacao: str = "",
) -> dict[str, Any]:
    reiv = _busca("Reivindicacao", "id_reivindicacao", id_reivindicacao)
    if not reiv:
        raise ValueError("Reivindicação inexistente.")
    if not _busca("Funcionario", "id_funcionario", int(id_funcionario)):
        raise ValueError("Funcionário inexistente.")

    status_novo = "Aprovada" if aprovado else "Recusada"
    status_anterior = reiv["status_analise"]
    reiv["status_analise"] = status_novo

    _inserir(
        "Atendimento",
        {
            "id_reivindicacao": id_reivindicacao,
            "id_funcionario": int(id_funcionario),
            "data_atendimento": _agora(),
            "resultado": status_novo,
            "observacao": observacao or None,
        },
    )

    registro = _busca("RegistroEncontro", "id_registro", reiv["id_registro"])
    if registro and aprovado:
        status_registro = registro["status"]
        registro["status"] = "Em devolução"
        registrar_historico(
            reiv["id_registro"],
            id_funcionario,
            status_registro,
            "Em devolução",
        )
    return deepcopy(reiv)


def listar_devolucoes() -> list[dict[str, Any]]:
    itens = []
    for devolucao in _BANCO["Devolucao"]:
        reiv = _busca(
            "Reivindicacao",
            "id_reivindicacao",
            devolucao["id_reivindicacao"],
        )
        funcionario = _busca(
            "Funcionario",
            "id_funcionario",
            devolucao["id_funcionario_responsavel"],
        )
        linha = deepcopy(devolucao)
        linha["reivindicacao"] = reiv["id_reivindicacao"] if reiv else "—"
        linha["funcionario"] = (
            _busca("Usuario", "id_usuario", funcionario["id_usuario"])["nome"]
            if funcionario
            else "—"
        )
        itens.append(linha)
    return itens


def criar_devolucao(dados: dict[str, Any]) -> dict[str, Any]:
    if not _busca(
        "Reivindicacao",
        "id_reivindicacao",
        int(dados["id_reivindicacao"]),
    ):
        raise ValueError("Reivindicação inexistente.")
    if any(
        d["id_reivindicacao"] == int(dados["id_reivindicacao"])
        for d in _BANCO["Devolucao"]
    ):
        raise ValueError("Esta reivindicação já possui uma devolução.")
    if not _busca(
        "Funcionario",
        "id_funcionario",
        int(dados["id_funcionario_responsavel"]),
    ):
        raise ValueError("Funcionário responsável inexistente.")

    devolucao = _inserir(
        "Devolucao",
        {
            "id_reivindicacao": int(dados["id_reivindicacao"]),
            "id_funcionario_responsavel": int(
                dados["id_funcionario_responsavel"]
            ),
            "descricao": dados.get("descricao") or None,
            "data_devolucao": _agora(),
        },
    )

    reiv = _busca(
        "Reivindicacao", "id_reivindicacao", devolucao["id_reivindicacao"]
    )
    registro = (
        _busca("RegistroEncontro", "id_registro", reiv["id_registro"])
        if reiv
        else None
    )
    if registro:
        status_registro = registro["status"]
        registro["status"] = "Devolvido"
        registrar_historico(
            registro["id_registro"],
            dados["id_funcionario_responsavel"],
            status_registro,
            "Devolvido",
        )
    return devolucao


def _anexar(
    dados: dict[str, Any], arquivo: bytes, nome: str, tipo: str
) -> dict[str, Any]:
    if not isinstance(arquivo, bytes) or not arquivo:
        raise ValueError("Arquivo vazio ou inválido.")
    if not (dados.get("id_objeto") or dados.get("id_devolucao")):
        raise ValueError("Informe o objeto ou a devolução de destino.")
    return _inserir(
        "Anexo",
        {
            "id_objeto": int(dados["id_objeto"]) if dados.get("id_objeto") else None,
            "id_devolucao": (
                int(dados["id_devolucao"]) if dados.get("id_devolucao") else None
            ),
            "nome_arquivo": nome,
            "tipo_arquivo": tipo or "application/octet-stream",
            "arquivo": arquivo,
        },
    )


def anexar_objeto(
    id_objeto: int, arquivo: bytes, nome: str, tipo: str
) -> dict[str, Any]:
    if not _busca("Objeto", "id_objeto", int(id_objeto)):
        raise ValueError("Objeto inexistente.")
    return _anexar({"id_objeto": id_objeto}, arquivo, nome, tipo)


def anexar_devolucao(
    id_devolucao: int, arquivo: bytes, nome: str, tipo: str
) -> dict[str, Any]:
    if not _busca("Devolucao", "id_devolucao", int(id_devolucao)):
        raise ValueError("Devolução inexistente.")
    return _anexar({"id_devolucao": id_devolucao}, arquivo, nome, tipo)


def contar_anexos_objeto(id_objeto: int) -> int:
    return sum(1 for a in _BANCO["Anexo"] if a["id_objeto"] == id_objeto)


def listar_anexos_objeto(id_objeto: int) -> list[dict[str, Any]]:
    return deepcopy(
        [
            {k: v for k, v in a.items() if k != "arquivo"}
            for a in _BANCO["Anexo"]
            if a["id_objeto"] == id_objeto
        ]
    )


def listar_anexos_devolucao(id_devolucao: int) -> list[dict[str, Any]]:
    return deepcopy(
        [
            {k: v for k, v in a.items() if k != "arquivo"}
            for a in _BANCO["Anexo"]
            if a["id_devolucao"] == id_devolucao
        ]
    )


def listar_aprovadas_sem_devolucao() -> list[dict[str, Any]]:
    """Reivindicações aprovadas que ainda não geraram devolução."""
    return [
        reiv
        for reiv in listar_reivindicacoes({"status_analise": "Aprovada"})
        if not any(
            d["id_reivindicacao"] == reiv["id_reivindicacao"]
            for d in _BANCO["Devolucao"]
        )
    ]
