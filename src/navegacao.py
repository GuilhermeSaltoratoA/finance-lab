
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components


PAGINAS = [
    "Início",
    "Investimentos",
    "Comparador",
    "Financiamentos",
    "Juros e multas",
    "Sobre"
]


CAMINHO_COMPONENTE = (
    Path(__file__).resolve().parent.parent
    / "components"
    / "navigation"
)


_componente_navegacao = components.declare_component(
    "financelab_navigation",
    path=str(CAMINHO_COMPONENTE)
)


def exibir_navegacao():

    if "pagina_financelab" not in st.session_state:

        st.session_state.pagina_financelab = "Início"

    pagina = _componente_navegacao(
        pagina=st.session_state.pagina_financelab,
        default=st.session_state.pagina_financelab,
        key="financelab_navigation"
    )

    if pagina in PAGINAS:

        if pagina != st.session_state.pagina_financelab:

            st.session_state.pagina_financelab = pagina

            st.rerun()

    return st.session_state.pagina_financelab
