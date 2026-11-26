"""Consulta pública dos postos de coleta e de suas localizações."""

from pathlib import Path
import sys

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import ui
from repositories import memoria

TITULO = "Postos de coleta"
DESCRICAO = "Veja onde entregar objetos encontrados: campus, prédio, horário e telefone."

ui.configurar(TITULO, DESCRICAO, ":material/place:")
ui.navegacao()
ui.cabecalho(TITULO, DESCRICAO)

postos = memoria.listar_postos()
campi = sorted({p["campus"] for p in postos})

with ui.card("filtro_postos"):
    st.subheader("Filtrar postos", anchor=False)
    campus = st.selectbox("Campus", ["Todos"] + campi, key="posto_campus")

visiveis = [p for p in postos if campus == "Todos" or p["campus"] == campus]

with ui.card("lista_postos"):
    st.subheader(f"Postos encontrados ({len(visiveis)})", anchor=False)
    if not visiveis:
        st.info("Nenhum posto de coleta corresponde ao filtro.")
    else:
        for posto in visiveis:
            with st.container(border=True):
                st.subheader(posto["nome_posto"], anchor=False)
                col_local, col_contato = st.columns(2)
                with col_local:
                    st.markdown(f"**Campus:** {posto['campus']}")
                    st.markdown(f"**Prédio/bloco:** {posto['bloco_predio']}")
                    st.markdown(
                        f"**Ponto de referência:** "
                        f"{posto['ponto_referencia'] or 'Não informado'}"
                    )
                with col_contato:
                    st.markdown(
                        f"**Horário:** "
                        f"{posto['horario_funcionamento'] or 'Não informado'}"
                    )
                    st.markdown(
                        f"**Telefone:** {posto['telefone'] or 'Não informado'}"
                    )
