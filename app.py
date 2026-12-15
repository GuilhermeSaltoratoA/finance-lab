import streamlit as st
import pandas as pd
import plotly.express as px

from src.calculos import juros_compostos
from src.formatacao import formatar_moeda

st.set_page_config(
    page_title="FinanceLab",
    page_icon="📊",
    layout="wide"
)

st.title("📊 FinanceLab")
st.subheader("Laboratório de ferramentas financeiras")

st.divider()
st.header("Simulador de investimentos")

col1, col2, col3, col4 = st.columns(4)

with col1:
    capital = st.number_input(
        "Capital inicial (R$)",
        min_value=0.0,
        value=1000.0
    )

with col2:
    aporte = st.number_input(
        "Aporte mensal (R$)",
        min_value=0.0,
        value=200.0
    )

with col3:
    taxa = st.number_input(
        "Taxa mensal (%)",
        min_value=0.0,
        max_value=100.0,
        value=1.0
    )

with col4:
    meses = st.number_input(
        "Período (meses)",
        min_value=1,
        max_value=600,
        value=12
    )

montante, juros, historico = juros_compostos(
    capital, taxa, meses, aporte
)

total_investido = capital + aporte * meses

st.divider()

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total investido",
    formatar_moeda(total_investido)
)

col2.metric(
    "Rendimentos",
    formatar_moeda(juros)
)

col3.metric(
    "Patrimônio final",
    formatar_moeda(montante)
)

st.divider()

st.subheader("Evolução patrimonial")

df = pd.DataFrame(historico)

fig = px.line(
    df,
    x="Mês",
    y=["Patrimônio", "Total investido"],
    markers=True,
    labels={"value": "Valor (R$)", "variable": "Indicador"},
    color_discrete_sequence=["#10b981", "#64748b"]
)

st.plotly_chart(fig, use_container_width=True)

st.subheader("Detalhamento mensal")

st.dataframe(
    df,
    hide_index=True,
    use_container_width=True
)