"""Formulários de registro de objetos encontrados e perdidos.

Cada registro cria o Objeto e o registro que aponta para ele
(ver encontro_service.registrar e perda_service.registrar).
"""

from datetime import date
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st

import ui
from services import encontro_service, perda_service
from services.comum import mensagem_erro_banco

TITULO = "Registros"
DESCRICAO = (
    "Registre objetos encontrados em um posto de coleta e objetos perdidos, "
    "informando os dados de cada situação."
)


def executar(acao, funcao, *args):
    """Chama o service e mostra o erro na tela. Devolve None se der erro.

    Erro de preenchimento (ValueError) vira aviso amarelo; erro do banco, vermelho.
    """
    try:
        return funcao(*args)
    except ValueError as erro:
        st.warning(str(erro))
    except Exception as erro:
        st.error(f"Não foi possível {acao}: {mensagem_erro_banco(erro)}")
    return None


ui.cabecalho(TITULO, DESCRICAO)

aba_encontro, aba_perda, aba_consulta = st.tabs(
    ["Objeto encontrado", "Objeto perdido", "Consultar registros"]
)

with aba_encontro:
    with ui.cartao("registro_encontro"):
        st.subheader("Registrar encontro", anchor=False)
        st.caption(
            "A entrega anônima é permitida: nesse caso, nenhum usuário é associado "
            "a quem encontrou o objeto."
        )
        with st.form("form_registro_encontro"):
            st.subheader("Dados do objeto", anchor=False)
            titulo = st.text_input("Título *", key="enc_titulo")
            id_categoria = ui.campo_id("ID da categoria", "enc_categoria", True)
            descricao = st.text_area("Descrição", key="enc_descricao")
            col_marca, col_cor = st.columns(2)
            with col_marca:
                marca = st.text_input("Marca", key="enc_marca")
            with col_cor:
                cor = st.text_input("Cor", key="enc_cor")

            st.divider()
            st.subheader("Entrega", anchor=False)
            id_posto = ui.campo_id("ID do posto de coleta", "enc_posto", True)
            id_funcionario = ui.campo_id(
                "ID do funcionário que recebeu", "enc_funcionario", True
            )
            local_exato = st.text_input("Local exato onde foi encontrado", key="enc_local")
            anonimo = st.checkbox(
                "Entrega anônima (não registrar quem encontrou)",
                value=True,
                key="enc_anonimo",
            )
            id_encontrou = ""
            if not anonimo:
                id_encontrou = ui.campo_id(
                    "ID de quem encontrou", "enc_usuario_encontrou", True
                )
            registrar = st.form_submit_button(
                "Registrar encontro", type="primary", width="stretch", key="enc_registrar"
            )

        if registrar:
            ids = executar(
                "registrar o encontro",
                encontro_service.registrar,
                {
                    "titulo": titulo,
                    "id_categoria": id_categoria,
                    "descricao": descricao,
                    "marca": marca,
                    "cor": cor,
                    "id_posto": id_posto,
                    "id_funcionario_recebeu": id_funcionario,
                    "local_exato_encontrado": local_exato,
                    "anonimo": anonimo,
                    "id_usuario_encontrou": id_encontrou,
                },
            )
            if ids:
                st.success(f"Objeto {ids[0]} e registro de encontro {ids[1]} criados.")

with aba_perda:
    with ui.cartao("registro_perda"):
        st.subheader("Registrar perda", anchor=False)
        with st.form("form_registro_perda"):
            titulo_perda = st.text_input("Título do objeto *", key="perda_titulo")
            id_categoria_perda = ui.campo_id("ID da categoria", "perda_categoria", True)
            descricao_perda = st.text_area("Descrição", key="perda_descricao")
            col_marca_perda, col_cor_perda = st.columns(2)
            with col_marca_perda:
                marca_perda = st.text_input("Marca", key="perda_marca")
            with col_cor_perda:
                cor_perda = st.text_input("Cor", key="perda_cor")

            st.divider()
            id_usuario = ui.campo_id("ID do usuário que perdeu", "perda_usuario", True)
            col_local, col_data = st.columns(2)
            with col_local:
                id_local = ui.campo_id("ID do local", "perda_local", True)
            with col_data:
                data_perda = st.date_input("Data da perda *", value=date.today(), key="perda_data")
            observacao = st.text_area("Observações", key="perda_observacao")
            registrar_perda = st.form_submit_button(
                "Registrar perda", type="primary", width="stretch", key="perda_registrar"
            )

        if registrar_perda:
            ids = executar(
                "registrar a perda",
                perda_service.registrar,
                {
                    "titulo": titulo_perda,
                    "id_categoria": id_categoria_perda,
                    "descricao": descricao_perda,
                    "marca": marca_perda,
                    "cor": cor_perda,
                    "id_usuario": id_usuario,
                    "id_local": id_local,
                    "data_perda": data_perda,
                    "observacao": observacao,
                },
            )
            if ids:
                st.success(f"Objeto {ids[0]} e registro de perda {ids[1]} criados.")

with aba_consulta:
    with ui.cartao("filtro_registros"):
        st.subheader("Filtrar registros", anchor=False)
        col_termo, col_status, col_periodo = st.columns(3)
        with col_termo:
            termo = st.text_input("Título do objeto", key="reg_filtro_titulo")
        with col_status:
            status = st.selectbox(
                "Status do objeto", ["Todos"] + ui.STATUS_OBJETO, key="reg_filtro_status"
            )
        with col_periodo:
            data_inicial = st.date_input("De", value=None, key="reg_data_inicial")
        consultar = st.button("Consultar", icon=":material/search:", key="reg_consultar")

    filtros = {
        "titulo": termo,
        "status": "" if status == "Todos" else status,
        "data_inicial": data_inicial,
    }

    with ui.cartao("lista_encontros"):
        st.subheader("Encontros", anchor=False)
        linhas_enc = []
        if consultar:
            encontros = executar("consultar os encontros", encontro_service.listar, filtros) or []
            linhas_enc = [
                {
                    "ID": r.id_registro,
                    "Objeto": f"{o.id_objeto} · {o.titulo}",
                    "Posto": r.id_posto,
                    "Quem encontrou": str(r.id_usuario_encontrou or "Anônimo"),
                    "Recebeu": r.id_funcionario_recebeu,
                    "Entrega": r.data_hora_entrega,
                    "Status": r.status,
                }
                for r, o in encontros
            ]
        if linhas_enc:
            st.dataframe(linhas_enc, hide_index=True, width="stretch")
        else:
            ui.tabela_vazia(
                ["ID", "Objeto", "Posto", "Quem encontrou", "Recebeu", "Entrega", "Status"],
                "Nenhum encontro carregado.",
            )

    with ui.cartao("lista_perdas"):
        st.subheader("Perdas", anchor=False)
        linhas_perda = []
        if consultar:
            perdas = executar("consultar as perdas", perda_service.listar, filtros) or []
            linhas_perda = [
                {
                    "ID": p.id_perda,
                    "Objeto": f"{o.id_objeto} · {o.titulo}",
                    "Local": p.id_local,
                    "Usuário": p.id_usuario,
                    "Data da perda": p.data_perda,
                    "Status": p.status,
                }
                for p, o in perdas
            ]
        if linhas_perda:
            st.dataframe(linhas_perda, hide_index=True, width="stretch")
        else:
            ui.tabela_vazia(
                ["ID", "Objeto", "Local", "Usuário", "Data da perda", "Status"],
                "Nenhuma perda carregada.",
            )
