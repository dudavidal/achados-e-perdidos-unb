"""Telas de objetos: CRUD padronizado e envio/visualização de fotos.

Fluxo preservado: tela → objeto_service/anexo_service → repositórios → MySQL.
"""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import pandas as pd
import streamlit as st

import ui
import ui_crud
from services import anexo_service, categoria_service, objeto_service
from services.comum import mensagem_erro_banco

TITULO = "Objetos"
DESCRICAO = (
    "Consulte, pesquise, edite e exclua objetos registrados por perdas ou "
    "encontros, e visualize as fotos enviadas."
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


def opcoes_objetos():
    return [
        (objeto.id_objeto, f"{objeto.titulo} · {objeto.status}")
        for objeto in objeto_service.listar({})
    ]


def opcoes_anexos():
    return [
        (anexo.id_anexo, f"{anexo.nome_arquivo}")
        for anexo in anexo_service.listar()
    ]


def listar_objetos():
    categorias = {
        categoria.id_categoria: categoria.nome_categoria
        for categoria in categoria_service.listar()
    }
    return [
        ui_crud.Registro(
            objeto.id_objeto,
            {
                "Título": objeto.titulo,
                "Descrição": ui.previa_descricao(objeto.descricao),
                "Categoria": categorias.get(objeto.id_categoria, "—"),
                "Marca": objeto.marca or "—",
                "Cor": objeto.cor or "—",
                "Status": objeto.status,
                "Cadastro": str(objeto.data_cadastro or "—"),
            },
            objeto.to_dict(),
            detalhes={"Descrição completa": objeto.descricao or "Sem descrição cadastrada."},
        )
        for objeto in objeto_service.listar({})
    ]


def detalhes_fotos(registro):
    """Mostra as fotos do objeto selecionado dentro do expander de detalhes."""
    fotos = executar("consultar as fotos", objeto_service.listar_fotos, registro.id) or []
    if not fotos:
        st.caption("Nenhuma foto cadastrada para este objeto.")
        return
    st.caption("Fotos do objeto")
    for foto in fotos:
        ui.visualizar_anexo(foto, key_prefix=f"detalhes_objeto_{registro.id}")


campos_objeto = [
    ui_crud.Campo("titulo", "Título", obrigatorio=True, max_chars=100),
    ui_crud.Campo(
        "id_categoria",
        "Categoria",
        tipo="opcoes",
        obrigatorio=True,
        opcoes=opcoes_categorias,
    ),
    ui_crud.Campo("descricao", "Descrição", tipo="area", max_chars=65535),
    ui_crud.Campo("marca", "Marca", max_chars=50),
    ui_crud.Campo("cor", "Cor", max_chars=30),
    ui_crud.Campo(
        "status",
        "Status",
        tipo="opcoes",
        obrigatorio=True,
        opcoes=list(ui.STATUS_OBJETO),
    ),
]

ui.cabecalho(TITULO, DESCRICAO)

aba_objetos, aba_fotos = st.tabs(["Objetos", "Fotos"])

with aba_objetos:
    ui_crud.crud(
        ui_crud.ConfigCRUD(
            chave="objetos",
            titulo="Objetos cadastrados",
            descricao=(
                "Pesquise por título, descrição, categoria ou status. "
                "Selecione uma linha para ver os detalhes e as fotos."
            ),
            colunas=["Título", "Descrição", "Categoria", "Marca", "Cor", "Status", "Cadastro"],
            campos_criar=[],
            campos_editar=campos_objeto,
            servico=objeto_service,
            permitir_criar=False,
            detalhes_extras=detalhes_fotos,
            listar=listar_objetos,
            filtros=[
                ui_crud.Filtro("id_categoria", "Categoria", opcoes_categorias),
                ui_crud.Filtro("status", "Status", list(ui.STATUS_OBJETO)),
            ],
            rotulo_registro="objeto",
            mensagem_vazia="Nenhum objeto cadastrado.",
            placeholder_busca="Pesquise por título, descrição, marca, cor ou categoria",
            aviso_exclusao=(
                "Objetos com registro de encontro/perda ou anexos podem impedir "
                "a exclusão."
            ),
        )
    )

with aba_fotos:
    with ui.cartao("fotos_objeto"):
        st.subheader("Enviar foto", anchor=False)
        id_objeto_foto = ui_crud.seletor("Objeto", opcoes_objetos, "obj_foto_objeto")
        arquivo = st.file_uploader(
            "Selecione uma imagem",
            type=["png", "jpg", "jpeg", "webp"],
            key="obj_foto_upload",
        )
        if arquivo is not None:
            st.image(arquivo, caption=arquivo.name, width=280)

        enviar = st.button(
            "Enviar foto", icon=":material/upload:", type="primary",
            disabled=id_objeto_foto is None or arquivo is None,
            key="obj_foto_enviar",
        )
        if enviar:
            # A imagem é gravada como dado binário (LONGBLOB) na tabela Anexo.
            id_anexo = executar(
                "enviar a foto", objeto_service.enviar_foto, id_objeto_foto, arquivo
            )
            if id_anexo:
                st.success(f"Foto salva no banco com o ID {id_anexo}.")

        st.divider()
        st.subheader("Fotos cadastradas", anchor=False)
        if id_objeto_foto is None:
            st.caption("Selecione um objeto para ver suas fotos.")
            fotos = []
        else:
            fotos = executar(
                "consultar as fotos", objeto_service.listar_fotos, id_objeto_foto
            ) or []
        if fotos:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "ID": foto.id_anexo,
                            "Arquivo": foto.nome_arquivo,
                            "Tipo": foto.tipo_arquivo,
                        }
                        for foto in fotos
                    ]
                ),
                hide_index=True,
                width="stretch",
            )
        else:
            ui.tabela_vazia(["ID", "Arquivo", "Tipo"], "Nenhuma foto para este objeto.")

    with ui.cartao("visualizar_foto"):
        st.subheader("Visualizar foto salva", anchor=False)
        id_anexo = ui_crud.seletor(
            "Foto", opcoes_anexos, "obj_foto_anexo", "— Selecione uma foto —"
        )
        if id_anexo is None:
            st.caption("Selecione uma foto para visualizar ou baixar o arquivo.")
        else:
            anexo = executar("carregar a foto", anexo_service.buscar, id_anexo)
            if anexo is not None:
                ui.visualizar_anexo(anexo, key_prefix="objeto_foto")
