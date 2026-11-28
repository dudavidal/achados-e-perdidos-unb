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


# ---------------------------------------------------------------------------
# Edição e exclusão dos registros (padrão: ID -> carregar -> alterar -> salvar)
# ---------------------------------------------------------------------------

MAPA_ENCONTRO = {
    "enc_edit_posto": "id_posto",
    "enc_edit_funcionario": "id_funcionario_recebeu",
    "enc_edit_usuario": "id_usuario_encontrou",
    "enc_edit_local": "local_exato_encontrado",
    "enc_edit_status": "status",
}
MAPA_PERDA = {
    "perda_edit_usuario": "id_usuario",
    "perda_edit_local": "id_local",
    "perda_edit_data": "data_perda",
    "perda_edit_descricao": "descricao",
    "perda_edit_status": "status",
}


def carregar(chave_sessao, mapa_widgets, funcao, id_registro, rotulo):
    """Busca o registro e inicializa os widgets do formulário de edição."""
    try:
        dados = funcao(id_registro).to_dict()
        st.session_state[chave_sessao] = dados
        for chave, campo in mapa_widgets.items():
            valor = dados.get(campo)
            if campo == "data_perda" and valor is not None:
                st.session_state[chave] = (
                    valor.date() if hasattr(valor, "date") else valor
                )
            else:
                st.session_state[chave] = "" if valor is None else str(valor)
        if chave_sessao == "encontro_em_edicao":
            st.session_state["enc_edit_anonimo"] = (
                dados.get("id_usuario_encontrou") is None
            )
        st.info(f"{rotulo}: dados carregados. Altere os campos e salve.")
    except ValueError as erro:
        st.warning(str(erro))
    except Exception as erro:
        st.error(f"Não foi possível carregar o {rotulo}: {mensagem_erro_banco(erro)}")


with st.expander("Editar ou excluir encontro", expanded=False):
    with ui.cartao("edicao_encontro"):
        st.subheader("Editar encontro", anchor=False)
        id_edicao = ui.campo_id("ID do encontro", "enc_edit_id", True)
        if st.button("Carregar dados", key="enc_edit_carregar"):
            carregar(
                "encontro_em_edicao",
                MAPA_ENCONTRO,
                encontro_service.buscar,
                id_edicao,
                "Encontro",
            )

        encontro_atual = st.session_state.get("encontro_em_edicao", {})
        anonimo_atual = encontro_atual.get("id_usuario_encontrou") is None

        with st.form("form_edicao_encontro"):
            anonimo_edicao = st.checkbox(
                "Entrega anônima (não registrar quem encontrou)",
                value=anonimo_atual,
                key="enc_edit_anonimo",
            )
            col_posto, col_func = st.columns(2)
            with col_posto:
                posto_edicao = ui.campo_id(
                    "ID do posto de coleta",
                    "enc_edit_posto",
                    True,
                    valor=encontro_atual.get("id_posto"),
                )
            with col_func:
                func_edicao = ui.campo_id(
                    "ID do funcionário que recebeu",
                    "enc_edit_funcionario",
                    True,
                    valor=encontro_atual.get("id_funcionario_recebeu"),
                )
            id_encontrou_edicao = ui.campo_id(
                "ID de quem encontrou",
                "enc_edit_usuario",
                obrigatorio=not anonimo_edicao,
                valor=encontro_atual.get("id_usuario_encontrou"),
            )
            local_edicao = st.text_input(
                "Local exato onde foi encontrado",
                value=encontro_atual.get("local_exato_encontrado") or "",
                key="enc_edit_local",
            )
            status_edicao = st.selectbox(
                "Status do objeto",
                ui.STATUS_OBJETO,
                index=(
                    ui.STATUS_OBJETO.index(encontro_atual["status"])
                    if encontro_atual.get("status") in ui.STATUS_OBJETO
                    else 0
                ),
                key="enc_edit_status",
            )
            salvar_edicao = st.form_submit_button(
                "Salvar alterações", type="primary", width="stretch", key="enc_edit_salvar"
            )

        if salvar_edicao:
            ok = executar(
                "atualizar o encontro",
                encontro_service.atualizar,
                id_edicao,
                {
                    "anonimo": anonimo_edicao,
                    "id_usuario_encontrou": id_encontrou_edicao,
                    "id_posto": posto_edicao,
                    "id_funcionario_recebeu": func_edicao,
                    "local_exato_encontrado": local_edicao,
                    "status": status_edicao,
                },
            )
            if ok:
                st.success(f"Encontro {id_edicao} atualizado.")
                st.session_state.pop("encontro_em_edicao", None)

    with ui.cartao("exclusao_encontro"):
        st.subheader("Excluir encontro", anchor=False)
        st.caption("Confira os dados antes de excluir. A exclusão não remove o objeto.")
        id_exclusao = ui.campo_id("ID do encontro", "enc_excluir_id", True)
        if st.button("Ver dados", icon=":material/visibility:", key="enc_ver_excluir"):
            try:
                registro = encontro_service.buscar(id_exclusao)
                st.session_state["encontro_para_excluir"] = registro.to_dict()
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                st.error(f"Não foi possível carregar o encontro: {mensagem_erro_banco(erro)}")

        alvo = st.session_state.get("encontro_para_excluir", {})
        if alvo:
            st.info(
                f"ID {alvo['id_registro']} · Objeto {alvo['id_objeto']} · "
                f"Posto {alvo['id_posto']} · Status {alvo['status']}"
            )
            if ui.confirmar_exclusao("encontro", "Excluir encontro"):
                if executar(
                    "excluir o encontro", encontro_service.excluir, alvo["id_registro"]
                ):
                    st.success(f"Encontro {alvo['id_registro']} excluído.")
                    st.session_state.pop("encontro_para_excluir", None)


with st.expander("Editar ou excluir perda", expanded=False):
    with ui.cartao("edicao_perda"):
        st.subheader("Editar perda", anchor=False)
        id_edicao_perda = ui.campo_id("ID da perda", "perda_edit_id", True)
        if st.button("Carregar dados", key="perda_edit_carregar"):
            carregar(
                "perda_em_edicao",
                MAPA_PERDA,
                perda_service.buscar,
                id_edicao_perda,
                "Perda",
            )

        perda_atual = st.session_state.get("perda_em_edicao", {})
        with st.form("form_edicao_perda"):
            col_usuario, col_local = st.columns(2)
            with col_usuario:
                usuario_edicao = ui.campo_id(
                    "ID do usuário que perdeu",
                    "perda_edit_usuario",
                    True,
                    valor=perda_atual.get("id_usuario"),
                )
            with col_local:
                local_edicao_perda = ui.campo_id(
                    "ID do local",
                    "perda_edit_local",
                    True,
                    valor=perda_atual.get("id_local"),
                )
            data_edicao = st.date_input(
                "Data da perda",
                value=perda_atual.get("data_perda"),
                key="perda_edit_data",
            )
            descricao_edicao = st.text_area(
                "Observações",
                value=perda_atual.get("descricao") or "",
                key="perda_edit_descricao",
            )
            status_edicao_perda = st.selectbox(
                "Status do objeto",
                ui.STATUS_OBJETO,
                index=(
                    ui.STATUS_OBJETO.index(perda_atual["status"])
                    if perda_atual.get("status") in ui.STATUS_OBJETO
                    else 0
                ),
                key="perda_edit_status",
            )
            salvar_perda = st.form_submit_button(
                "Salvar alterações",
                type="primary",
                width="stretch",
                key="perda_edit_salvar",
            )

        if salvar_perda:
            ok = executar(
                "atualizar a perda",
                perda_service.atualizar,
                id_edicao_perda,
                {
                    "id_usuario": usuario_edicao,
                    "id_local": local_edicao_perda,
                    "data_perda": data_edicao,
                    "observacao": descricao_edicao,
                    "status": status_edicao_perda,
                },
            )
            if ok:
                st.success(f"Perda {id_edicao_perda} atualizada.")
                st.session_state.pop("perda_em_edicao", None)

    with ui.cartao("exclusao_perda"):
        st.subheader("Excluir perda", anchor=False)
        st.caption("Confira os dados antes de excluir. A exclusão não remove o objeto.")
        id_exclusao_perda = ui.campo_id("ID da perda", "perda_excluir_id", True)
        if st.button("Ver dados", icon=":material/visibility:", key="perda_ver_excluir"):
            try:
                registro = perda_service.buscar(id_exclusao_perda)
                st.session_state["perda_para_excluir"] = registro.to_dict()
            except ValueError as erro:
                st.warning(str(erro))
            except Exception as erro:
                st.error(f"Não foi possível carregar a perda: {mensagem_erro_banco(erro)}")

        alvo_perda = st.session_state.get("perda_para_excluir", {})
        if alvo_perda:
            st.info(
                f"ID {alvo_perda['id_perda']} · Objeto {alvo_perda['id_objeto']} · "
                f"Usuário {alvo_perda['id_usuario']} · Status {alvo_perda['status']}"
            )
            if ui.confirmar_exclusao("perda", "Excluir perda"):
                if executar(
                    "excluir a perda", perda_service.excluir, alvo_perda["id_perda"]
                ):
                    st.success(f"Perda {alvo_perda['id_perda']} excluída.")
                    st.session_state.pop("perda_para_excluir", None)
