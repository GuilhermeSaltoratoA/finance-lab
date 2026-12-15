import streamlit as st
from src.calculos import juros_compostos

st.set_page_config(
    page_title="FinanceLab",
    page_icon="📊",
    layout="wide"
)

st.title("📊 FinanceLab")
st.subheader("Laboratório de ferramentas financeiras")

st.divider()

st.header("Calculadora de juros compostos")

col1, col2, col3 = st.columns(3)

with col1:
    capital = st.number_input(
        "Capital inicial (R$)",
        min_value=0.0,
        value=1000.0
    )

with col2:
    taxa = st.number_input(
        "Taxa mensal (%)",
        min_value=0.0,
        value=1.0
    )

with col3:
    meses = st.number_input(
        "Período (meses)",
        min_value=1,
        value=12
    )

montante, juros = juros_compostos(
    capital, taxa, meses
)

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Capital inicial", f"R$ {capital:.2f}")

with col2:
    st.metric("Total em juros", f"R$ {juros:.2f}")

with col3:
    st.metric("Montante final", f"R$ {montante:.2f}")