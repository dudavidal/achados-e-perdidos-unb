"""Cadastros auxiliares com CRUD padronizado.

As telas chamam apenas services; a interface usa componentes nativos do
Streamlit (pesquisa, filtros, tabela selecionável e diálogos de formulário).
"""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui
import ui_crud
from services import categoria_service, local_service, posto_coleta_service

TITULO = "Cadastros auxiliares"
DESCRICAO = (
    "Gerencie as categorias de objetos, os locais da universidade e os postos "
    "de coleta usados nos demais formulários."
)


def opcoes_locais():
    return [
        (
            local.id_local,
            " · ".join(
                parte
                for parte in (
                    local.campus,
                    local.bloco_predio,
                    local.ponto_referencia,
                )
                if parte
            ),
        )
        for local in local_service.listar()
    ]


def opcoes_campus():
    return sorted({local.campus for local in local_service.listar() if local.campus})


def listar_categorias():
    return [
        ui_crud.Registro(
            categoria.id_categoria,
            {
                "Nome": categoria.nome_categoria,
                "Descrição": categoria.descricao or "—",
            },
            categoria.to_dict(),
        )
        for categoria in categoria_service.listar()
    ]


def listar_locais():
    return [
        ui_crud.Registro(
            local.id_local,
            {
                "Campus": local.campus,
                "Bloco ou prédio": local.bloco_predio,
                "Ponto de referência": local.ponto_referencia or "—",
            },
            local.to_dict(),
        )
        for local in local_service.listar()
    ]


def listar_postos():
    locais = {local.id_local: local for local in local_service.listar()}
    registros = []
    for posto in posto_coleta_service.listar():
        local = locais.get(posto.id_local)
        brutos = posto.to_dict()
        brutos["campus"] = local.campus if local else ""
        registros.append(
            ui_crud.Registro(
                posto.id_posto,
                {
                    "Nome": posto.nome_posto,
                    "Local": (
                        f"{local.campus} · {local.bloco_predio}" if local else "—"
                    ),
                    "Horário": posto.horario_funcionamento or "—",
                    "Telefone": posto.telefone or "—",
                },
                brutos,
            )
        )
    return registros


campos_categoria = [
    ui_crud.Campo("nome_categoria", "Nome da categoria", obrigatorio=True, max_chars=50),
    ui_crud.Campo("descricao", "Descrição", tipo="area", max_chars=65535),
]

campos_local = [
    ui_crud.Campo("campus", "Campus", obrigatorio=True, max_chars=50),
    ui_crud.Campo("bloco_predio", "Bloco ou prédio", obrigatorio=True, max_chars=100),
    ui_crud.Campo("ponto_referencia", "Ponto de referência", max_chars=150),
]

campos_posto = [
    ui_crud.Campo("nome_posto", "Nome do posto", obrigatorio=True, max_chars=100),
    ui_crud.Campo(
        "id_local",
        "Local",
        tipo="opcoes",
        obrigatorio=True,
        opcoes=opcoes_locais,
        ajuda="Selecione o campus/bloco onde o posto funciona.",
    ),
    ui_crud.Campo("horario_funcionamento", "Horário de funcionamento", max_chars=100),
    ui_crud.Campo("telefone", "Telefone", max_chars=15),
]

ui.cabecalho(TITULO, DESCRICAO)

aba_categorias, aba_locais, aba_postos = st.tabs(
    ["Categorias", "Locais", "Postos de coleta"]
)

with aba_categorias:
    ui_crud.crud(
        ui_crud.ConfigCRUD(
            chave="categorias",
            titulo="Categorias",
            descricao="Cadastre, pesquise, edite e exclua as categorias dos objetos.",
            colunas=["Nome", "Descrição"],
            campos_criar=campos_categoria,
            campos_editar=campos_categoria,
            servico=categoria_service,
            listar=listar_categorias,
            rotulo_registro="categoria",
            mensagem_vazia="Nenhuma categoria cadastrada.",
            placeholder_busca="Pesquise pelo nome ou pela descrição",
        )
    )

with aba_locais:
    ui_crud.crud(
        ui_crud.ConfigCRUD(
            chave="locais",
            titulo="Locais",
            descricao="Cadastre, pesquise, edite e exclua os locais da universidade.",
            colunas=["Campus", "Bloco ou prédio", "Ponto de referência"],
            campos_criar=campos_local,
            campos_editar=campos_local,
            servico=local_service,
            listar=listar_locais,
            rotulo_registro="local",
            mensagem_vazia="Nenhum local cadastrado.",
            placeholder_busca="Pesquise por campus, bloco ou ponto de referência",
        )
    )

with aba_postos:
    ui_crud.crud(
        ui_crud.ConfigCRUD(
            chave="postos",
            titulo="Postos de coleta",
            descricao="Cadastre, pesquise, edite e exclua os postos de coleta.",
            colunas=["Nome", "Local", "Horário", "Telefone"],
            campos_criar=campos_posto,
            campos_editar=campos_posto,
            servico=posto_coleta_service,
            listar=listar_postos,
            filtros=[ui_crud.Filtro("campus", "Campus", opcoes_campus)],
            rotulo_registro="posto de coleta",
            mensagem_vazia="Nenhum posto de coleta cadastrado.",
            placeholder_busca="Pesquise pelo nome do posto ou pelo local",
            aviso_exclusao=(
                "Postos vinculados a funcionários ou registros podem impedir a exclusão."
            ),
        )
    )
