"""Registros de encontro e perda com CRUD padronizado.

O cadastro continua chamando ``registrar``: cria o Objeto e o registro
relacionado. Edição, exclusão e consultas seguem para os services de origem.
"""

from datetime import date
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import pandas as pd
import streamlit as st

import ui
import ui_crud
from services import (
    categoria_service,
    encontro_service,
    exclusao_registro_service,
    funcionario_service,
    local_service,
    objeto_service,
    perda_service,
    posto_coleta_service,
    usuario_service,
)
from services.comum import mensagem_erro_banco

TITULO = "Registros"
DESCRICAO = (
    "Registre objetos encontrados em um posto de coleta e objetos perdidos, "
    "informando os dados de cada situação."
)


def executar(acao, funcao, *args):
    try:
        return funcao(*args)
    except ValueError as erro:
        st.warning(str(erro))
    except Exception as erro:
        st.error(f"Não foi possível {acao}: {mensagem_erro_banco(erro)}")
    return None


def opcoes_categorias():
    return [
        (categoria.id_categoria, categoria.nome_categoria)
        for categoria in categoria_service.listar()
    ]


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
            posto.nome_posto
            + (
                f" · {locais[posto.id_local].campus}"
                if posto.id_local in locais
                else ""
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
                f" · {funcionario.cargo}"
            ),
        )
        for funcionario in funcionario_service.listar()
    ]


def opcoes_locais():
    return [
        (local.id_local, f"{local.campus} · {local.bloco_predio}")
        for local in local_service.listar()
    ]


def opcoes_encontros():
    return [
        (
            registro.id_registro,
            f"{objeto.titulo} · {registro.status} · {registro.data_hora_entrega}",
        )
        for registro, objeto in encontro_service.listar({})
    ]


def buscar_encontro(id_registro):
    """Devolve o encontro com o campo derivado 'anonimo' para o formulário."""
    registro = encontro_service.buscar(id_registro)
    dados = registro.to_dict()
    dados["anonimo"] = registro.id_usuario_encontrou is None
    return dados


def buscar_perda(id_perda):
    """Devolve a perda com o campo 'observacao' usado no formulário."""
    perda = perda_service.buscar(id_perda)
    dados = perda.to_dict()
    dados["observacao"] = perda.descricao or ""
    return dados


def listar_encontros():
    usuarios = {usuario.id_usuario: usuario for usuario in usuario_service.listar({})}
    postos = {posto.id_posto: posto for posto in posto_coleta_service.listar()}
    funcionarios = {
        funcionario.id_funcionario: funcionario
        for funcionario in funcionario_service.listar()
    }
    registros = []
    for registro, objeto in encontro_service.listar({}):
        usuario = usuarios.get(registro.id_usuario_encontrou)
        posto = postos.get(registro.id_posto)
        funcionario = funcionarios.get(registro.id_funcionario_recebeu)
        brutos = registro.to_dict()
        brutos["status_objeto"] = objeto.status if objeto else ""
        registros.append(
            ui_crud.Registro(
                registro.id_registro,
                {
                    "Objeto": objeto.titulo if objeto else "—",
                    "Descrição": ui.previa_descricao(objeto.descricao if objeto else None),
                    "Posto": posto.nome_posto if posto else "—",
                    "Quem encontrou": usuario.nome if usuario else "Anônimo",
                    "Recebeu": funcionario.cargo if funcionario else "—",
                    "Entrega": str(registro.data_hora_entrega or "—"),
                    "Status": registro.status,
                },
                brutos,
                detalhes={
                    "Descrição completa": (
                        (objeto.descricao or "Sem descrição cadastrada.")
                        if objeto
                        else "Objeto não encontrado."
                    )
                },
            )
        )
    return registros


def listar_perdas():
    usuarios = {usuario.id_usuario: usuario for usuario in usuario_service.listar({})}
    locais = {local.id_local: local for local in local_service.listar()}
    registros = []
    for perda, objeto in perda_service.listar({}):
        usuario = usuarios.get(perda.id_usuario)
        local = locais.get(perda.id_local)
        brutos = perda.to_dict()
        brutos["status_objeto"] = objeto.status if objeto else ""
        registros.append(
            ui_crud.Registro(
                perda.id_perda,
                {
                    "Objeto": objeto.titulo if objeto else "—",
                    "Descrição": ui.previa_descricao(objeto.descricao if objeto else None),
                    "Local": f"{local.campus} · {local.bloco_predio}" if local else "—",
                    "Usuário": usuario.nome if usuario else "—",
                    "Data da perda": str(perda.data_perda or "—"),
                    "Status": perda.status,
                },
                brutos,
                detalhes={
                    "Descrição completa": (
                        (objeto.descricao or "Sem descrição cadastrada.")
                        if objeto
                        else "Objeto não encontrado."
                    ),
                    "Observações da perda": perda.descricao or "Sem observações.",
                },
            )
        )
    return registros


dados_objeto = [
    ui_crud.Campo("titulo", "Título", obrigatorio=True, max_chars=100),
    ui_crud.Campo(
        "id_categoria", "Categoria", tipo="opcoes", obrigatorio=True,
        opcoes=opcoes_categorias,
    ),
    ui_crud.Campo("descricao", "Descrição", tipo="area", max_chars=65535),
    ui_crud.Campo("marca", "Marca", max_chars=50),
    ui_crud.Campo("cor", "Cor", max_chars=30),
]

campo_foto = ui_crud.Campo(
    "foto",
    "Foto do objeto",
    tipo="arquivo",
    ajuda="Opcional. A foto é gravada no banco junto com o registro.",
)

campos_encontro_criar = dados_objeto + [
    campo_foto,
    ui_crud.Campo("titulo_secao", "Dados da entrega", tipo="titulo"),
    ui_crud.Campo(
        "id_posto", "Posto de coleta", tipo="opcoes", obrigatorio=True,
        opcoes=opcoes_postos,
    ),
    ui_crud.Campo(
        "id_funcionario_recebeu", "Funcionário que recebeu", tipo="opcoes",
        obrigatorio=True, opcoes=opcoes_funcionarios,
    ),
    ui_crud.Campo("local_exato_encontrado", "Local exato onde foi encontrado", max_chars=150),
    ui_crud.Campo(
        "anonimo", "Entrega anônima (não registrar quem encontrou)",
        tipo="booleano", valor_fixo=True,
    ),
    ui_crud.Campo(
        "id_usuario_encontrou", "Quem encontrou", tipo="opcoes",
        opcoes=opcoes_usuarios, permitir_vazio=True,
        limpar_quando=("anonimo", True),
        ajuda="Ignorado quando a entrega é anônima.",
    ),
    ui_crud.Campo(
        "status", "Status", tipo="fixo", oculto=True, valor_fixo="Encontrado"
    ),
]

campos_encontro_editar = [
    ui_crud.Campo(
        "anonimo", "Entrega anônima (não registrar quem encontrou)", tipo="booleano"
    ),
    ui_crud.Campo(
        "id_usuario_encontrou", "Quem encontrou", tipo="opcoes",
        opcoes=opcoes_usuarios, permitir_vazio=True,
        limpar_quando=("anonimo", True),
        ajuda="Ignorado quando a entrega é anônima.",
    ),
    ui_crud.Campo(
        "id_posto", "Posto de coleta", tipo="opcoes", obrigatorio=True,
        opcoes=opcoes_postos,
    ),
    ui_crud.Campo(
        "id_funcionario_recebeu", "Funcionário que recebeu", tipo="opcoes",
        obrigatorio=True, opcoes=opcoes_funcionarios,
    ),
    ui_crud.Campo("local_exato_encontrado", "Local exato onde foi encontrado", max_chars=150),
    ui_crud.Campo(
        "status", "Status", tipo="opcoes", obrigatorio=True,
        opcoes=list(ui.STATUS_ENCONTRO),
    ),
]

campos_perda_criar = dados_objeto + [
    campo_foto,
    ui_crud.Campo("titulo_secao", "Dados da perda", tipo="titulo"),
    ui_crud.Campo(
        "id_usuario", "Usuário que perdeu", tipo="opcoes", obrigatorio=True,
        opcoes=opcoes_usuarios,
    ),
    ui_crud.Campo(
        "id_local", "Local da perda", tipo="opcoes", obrigatorio=True,
        opcoes=opcoes_locais,
    ),
    ui_crud.Campo("data_perda", "Data da perda", tipo="data", valor_fixo=date.today()),
    ui_crud.Campo("observacao", "Observações", tipo="area", max_chars=65535),
    ui_crud.Campo(
        "status", "Status", tipo="fixo", oculto=True, valor_fixo="Perda em aberto"
    ),
]

campos_perda_editar = [
    ui_crud.Campo(
        "id_usuario", "Usuário que perdeu", tipo="opcoes", obrigatorio=True,
        opcoes=opcoes_usuarios,
    ),
    ui_crud.Campo(
        "id_local", "Local da perda", tipo="opcoes", obrigatorio=True,
        opcoes=opcoes_locais,
    ),
    ui_crud.Campo("data_perda", "Data da perda", tipo="data"),
    ui_crud.Campo("observacao", "Observações", tipo="area", max_chars=65535),
    ui_crud.Campo(
        "status", "Status", tipo="opcoes", obrigatorio=True,
        opcoes=list(ui.STATUS_PERDA),
    ),
]

ui.cabecalho(TITULO, DESCRICAO)

aba_encontro, aba_perda, aba_consulta = st.tabs(
    ["Encontros", "Perdas", "Consultar registros"]
)

with aba_encontro:
    ui_crud.crud(
        ui_crud.ConfigCRUD(
            chave="encontros",
            titulo="Objetos encontrados",
            descricao=(
                "O cadastro cria o objeto e o registro de encontro. A entrega "
                "anônima é permitida."
            ),
            colunas=["Objeto", "Descrição", "Posto", "Quem encontrou", "Recebeu", "Entrega", "Status"],
            campos_criar=campos_encontro_criar,
            campos_editar=campos_encontro_editar,
            servico=encontro_service,
            criar=encontro_service.registrar,
            buscar=buscar_encontro,
            listar=listar_encontros,
            filtros=[
                ui_crud.Filtro("id_posto", "Posto", opcoes_postos),
                ui_crud.Filtro("status", "Status", list(ui.STATUS_OBJETO)),
            ],
            rotulo_registro="encontro",
            mensagem_vazia="Nenhum encontro cadastrado.",
            placeholder_busca="Pesquise por objeto, descrição, posto, usuário ou status",
            aviso_exclusao=(
                "A confirmação mostra o que será excluído. Registros com "
                "reivindicação, atendimento ou devolução não podem ser removidos."
            ),
            descrever_exclusao=exclusao_registro_service.descrever_encontro,
        )
    )

with aba_perda:
    ui_crud.crud(
        ui_crud.ConfigCRUD(
            chave="perdas",
            titulo="Objetos perdidos",
            descricao="O cadastro cria o objeto e o registro de perda.",
            colunas=["Objeto", "Descrição", "Local", "Usuário", "Data da perda", "Status"],
            campos_criar=campos_perda_criar,
            campos_editar=campos_perda_editar,
            servico=perda_service,
            criar=perda_service.registrar,
            buscar=buscar_perda,
            listar=listar_perdas,
            filtros=[
                ui_crud.Filtro("id_local", "Local", opcoes_locais),
                ui_crud.Filtro("status", "Status", list(ui.STATUS_PERDA)),
            ],
            rotulo_registro="perda",
            mensagem_vazia="Nenhuma perda cadastrada.",
            placeholder_busca="Pesquise por objeto, descrição, local, usuário ou status",
            aviso_exclusao=(
                "A confirmação mostra o que será excluído. Registros com "
                "reivindicação, atendimento ou devolução não podem ser removidos."
            ),
            descrever_exclusao=exclusao_registro_service.descrever_perda,
        )
    )

with aba_consulta:
    with ui.cartao("filtro_registros"):
        st.subheader("Consultar registros", anchor=False)
        col_termo, col_status, col_periodo = st.columns(3)
        with col_termo:
            termo = st.text_input(
                "Título ou descrição do objeto", key="reg_filtro_titulo"
            )
        with col_status:
            status = st.selectbox(
                "Status do objeto", ["Todos"] + ui.STATUS_OBJETO, key="reg_filtro_status"
            )
        with col_periodo:
            data_inicial = st.date_input("A partir de", value=None, key="reg_data_inicial")

    filtros = {
        "titulo": termo,
        "descricao": termo,
        "status": "" if status == "Todos" else status,
        "data_inicial": data_inicial,
    }
    encontros = executar("consultar os encontros", encontro_service.listar, filtros) or []
    perdas = executar("consultar as perdas", perda_service.listar, filtros) or []

    with ui.cartao("lista_encontros"):
        st.subheader("Encontros", anchor=False)
        if encontros:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "ID": registro.id_registro,
                            "Objeto": f"{objeto.id_objeto} · {objeto.titulo}",
                            "Descrição": ui.previa_descricao(objeto.descricao),
                            "Posto": registro.id_posto,
                            "Quem encontrou": str(registro.id_usuario_encontrou or "Anônimo"),
                            "Recebeu": registro.id_funcionario_recebeu,
                            "Entrega": registro.data_hora_entrega,
                            "Status": registro.status,
                        }
                        for registro, objeto in encontros
                    ]
                ),
                hide_index=True,
                width="stretch",
            )
        else:
            ui.tabela_vazia(
                ["ID", "Objeto", "Descrição", "Posto", "Quem encontrou", "Recebeu", "Entrega", "Status"],
                "Nenhum encontro encontrado com esses filtros.",
            )

    with ui.cartao("lista_perdas"):
        st.subheader("Perdas", anchor=False)
        if perdas:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "ID": perda.id_perda,
                            "Objeto": f"{objeto.id_objeto} · {objeto.titulo}",
                            "Descrição": ui.previa_descricao(objeto.descricao),
                            "Local": perda.id_local,
                            "Usuário": perda.id_usuario,
                            "Data da perda": perda.data_perda,
                            "Status": perda.status,
                        }
                        for perda, objeto in perdas
                    ]
                ),
                hide_index=True,
                width="stretch",
            )
        else:
            ui.tabela_vazia(
                ["ID", "Objeto", "Descrição", "Local", "Usuário", "Data da perda", "Status"],
                "Nenhuma perda encontrada com esses filtros.",
            )

    with ui.cartao("detalhes_objetos_consulta"):
        st.subheader("Detalhes do objeto", anchor=False)
        objetos_consulta = {
            objeto.id_objeto: objeto
            for _, objeto in list(encontros or []) + list(perdas or [])
        }
        opcoes_detalhes = [
            (id_objeto, f"{objeto.titulo} · {id_objeto}")
            for id_objeto, objeto in objetos_consulta.items()
        ]
        id_detalhe = ui_crud.seletor(
            "Objeto", opcoes_detalhes, "reg_detalhe_objeto", "— Selecione um objeto —"
        )
        if id_detalhe is None:
            st.caption("Selecione um objeto para ver a descrição completa.")
        else:
            fotos = executar(
                "consultar as fotos", objeto_service.listar_fotos, id_detalhe
            ) or []
            ui.detalhes_objeto(
                objetos_consulta[id_detalhe], fotos, chave="reg_detalhes_objeto"
            )

    with ui.cartao("historico_registros"):
        st.subheader("Histórico de status", anchor=False)
        id_registro = ui_crud.seletor(
            "Encontro", opcoes_encontros, "reg_historico_encontro"
        )
        if id_registro is None:
            st.caption("Selecione um encontro para consultar o histórico.")
            historico = []
        else:
            historico = executar(
                "consultar o histórico", encontro_service.listar_historico, id_registro
            ) or []
        if historico:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "De": item.status_anterior,
                            "Para": item.status_novo,
                            "Funcionário": str(item.id_funcionario or "-"),
                            "Data": item.data_alteracao,
                        }
                        for item in historico
                    ]
                ),
                hide_index=True,
                width="stretch",
            )
        else:
            ui.tabela_vazia(
                ["De", "Para", "Funcionário", "Data"],
                "Nenhuma alteração de status para este encontro.",
            )
