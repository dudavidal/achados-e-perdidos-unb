"""CRUD de Usuário e de Funcionário com a interface padronizada.

Fluxo preservado: tela → service → repositório → MySQL. Os IDs são usados
apenas internamente; a interface mostra nomes, e-mails, cargos e postos.
"""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui
import ui_crud
from services import funcionario_service, usuario_service
from services import local_service, posto_coleta_service

TITULO = "Usuários e funcionários"
DESCRICAO = (
    "Cadastre e consulte usuários da entidade Usuario e gerencie o vínculo de "
    "funcionários com os postos de coleta."
)


def opcoes_usuarios():
    return [
        (usuario.id_usuario, f"{usuario.nome} · {usuario.email}")
        for usuario in usuario_service.listar({})
    ]


def opcoes_postos():
    locais = {local.id_local: local for local in local_service.listar()}
    return [
        (
            posto.id_posto,
            (
                f"{posto.nome_posto} · "
                f"{locais[posto.id_local].campus if posto.id_local in locais else '—'}"
            ),
        )
        for posto in posto_coleta_service.listar()
    ]


def opcoes_funcionarios():
    usuarios = {usuario.id_usuario: usuario for usuario in usuario_service.listar({})}
    return [
        (
            funcionario.id_funcionario,
            (
                f"{usuarios[funcionario.id_usuario].nome if funcionario.id_usuario in usuarios else 'Usuário ' + str(funcionario.id_usuario)}"
                f" · {funcionario.cargo} ({funcionario.matricula_servidor})"
            ),
        )
        for funcionario in funcionario_service.listar()
    ]


def listar_usuarios():
    return [
        ui_crud.Registro(
            usuario.id_usuario,
            {
                "Nome": usuario.nome,
                "CPF": usuario.cpf or "—",
                "E-mail": usuario.email,
                "Telefone": usuario.telefone or "—",
                "Tipo": usuario.tipo_usuario,
            },
            usuario.to_dict(),
        )
        for usuario in usuario_service.listar({})
    ]


def listar_funcionarios():
    usuarios = {usuario.id_usuario: usuario for usuario in usuario_service.listar({})}
    postos = {posto.id_posto: posto for posto in posto_coleta_service.listar()}
    registros = []
    for funcionario in funcionario_service.listar():
        usuario = usuarios.get(funcionario.id_usuario)
        posto = postos.get(funcionario.id_posto)
        registros.append(
            ui_crud.Registro(
                funcionario.id_funcionario,
                {
                    "Usuário": usuario.nome if usuario else "—",
                    "Matrícula": funcionario.matricula_servidor,
                    "Cargo": funcionario.cargo,
                    "Posto": posto.nome_posto if posto else "—",
                },
                funcionario.to_dict(),
            )
        )
    return registros


campos_usuario = [
    ui_crud.Campo("nome", "Nome completo", obrigatorio=True, max_chars=100),
    ui_crud.Campo(
        "cpf",
        "CPF",
        ajuda="Opcional. Quando informado, deve ter exatamente 11 números.",
    ),
    ui_crud.Campo("email", "E-mail", obrigatorio=True, max_chars=100),
    ui_crud.Campo("telefone", "Telefone", max_chars=15),
    ui_crud.Campo(
        "tipo_usuario",
        "Tipo de usuário",
        tipo="opcoes",
        obrigatorio=True,
        opcoes=list(ui.TIPOS_USUARIO),
    ),
]

campos_funcionario = [
    ui_crud.Campo(
        "id_usuario",
        "Usuário",
        tipo="opcoes",
        obrigatorio=True,
        opcoes=opcoes_usuarios,
        ajuda="Selecione o usuário que recebeu o vínculo.",
    ),
    ui_crud.Campo(
        "id_posto",
        "Posto de coleta",
        tipo="opcoes",
        obrigatorio=True,
        opcoes=opcoes_postos,
    ),
    ui_crud.Campo(
        "matricula_servidor", "Matrícula do servidor", obrigatorio=True, max_chars=20
    ),
    ui_crud.Campo("cargo", "Cargo", obrigatorio=True, max_chars=50),
]

ui.cabecalho(TITULO, DESCRICAO)

aba_usuarios, aba_funcionarios = st.tabs(["Usuários", "Funcionários"])

with aba_usuarios:
    ui_crud.crud(
        ui_crud.ConfigCRUD(
            chave="usuarios",
            titulo="Usuários",
            descricao="Cadastre e consulte usuários. Não é conta nem senha de acesso.",
            colunas=["Nome", "CPF", "E-mail", "Telefone", "Tipo"],
            campos_criar=campos_usuario,
            campos_editar=campos_usuario,
            servico=usuario_service,
            listar=listar_usuarios,
            filtros=[
                ui_crud.Filtro("tipo_usuario", "Tipo", list(ui.TIPOS_USUARIO))
            ],
            rotulo_registro="usuário",
            mensagem_vazia="Nenhum usuário cadastrado.",
            placeholder_busca="Pesquise por nome, CPF, e-mail ou telefone",
            aviso_exclusao=(
                "Usuários vinculados a funcionários, registros ou reivindicações "
                "podem impedir a exclusão."
            ),
        )
    )

with aba_funcionarios:
    ui_crud.crud(
        ui_crud.ConfigCRUD(
            chave="funcionarios",
            titulo="Funcionários",
            descricao="Vincule usuários aos postos de coleta e acompanhe os vínculos.",
            colunas=["Usuário", "Matrícula", "Cargo", "Posto"],
            campos_criar=campos_funcionario,
            campos_editar=campos_funcionario,
            servico=funcionario_service,
            listar=listar_funcionarios,
            rotulo_registro="funcionário",
            mensagem_vazia="Nenhum funcionário vinculado.",
            placeholder_busca="Pesquise por usuário, matrícula, cargo ou posto",
            aviso_exclusao=(
                "Funcionários com atendimentos, devoluções ou registros vinculados "
                "podem impedir a exclusão."
            ),
        )
    )
