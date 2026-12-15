import streamlit as st
import pandas as pd
import plotly.express as px

from streamlit_option_menu import option_menu

from src.calculos import juros_compostos
from src.formatacao import formatar_moeda


# Configuração da página
st.set_page_config(
    page_title="FinanceLab",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Menu lateral
with st.sidebar:
    st.title("📊 FinanceLab")
    st.caption("Inteligência financeira")

    st.divider()

    pagina = option_menu(
        menu_title="Navegação",

        options=[
            "Visão geral",
            "Investimentos",
            "Financiamentos",
            "Juros e multas",
            "Sobre o projeto"
        ],

        icons=[
            "grid",
            "graph-up-arrow",
            "bank",
            "calculator",
            "info-circle"
        ],

        menu_icon="list",
        default_index=1,

        styles={
            "container": {
                "padding": "0!important",
                "background-color": "#1E293B"
            },

            "icon": {
                "color": "#94A3B8",
                "font-size": "17px"
            },

            "nav-link": {
                "font-size": "14px",
                "text-align": "left",
                "margin": "5px 0px",
                "padding": "12px",
                "border-radius": "8px",
                "color": "#CBD5E1",
                "--hover-color": "#334155"
            },

            "nav-link-selected": {
                "background-color": "#065F46",
                "color": "#ECFDF5",
                "font-weight": "600"
            },

            "menu-title": {
                "font-size": "14px",
                "color": "#94A3B8"
            }
        }
    )

    st.divider()

    st.caption("FinanceLab v0.1.0")
    st.caption("Desenvolvido por Guilherme Alves")


# Cabeçalho principal
st.title("📊 FinanceLab")
st.subheader("Laboratório de ferramentas financeiras")

st.divider()


# Simulador de investimentos
st.header("Simulador de investimentos")

st.caption(
    "Simule seus investimentos e acompanhe "
    "a evolução do seu patrimônio."
)


# Campos de entrada
col1, col2, col3, col4 = st.columns(4)

with col1:
    capital = st.number_input(
        "Capital inicial (R$)",
        min_value=0.0,
        value=1000.0,
        step=100.0
    )

with col2:
    aporte = st.number_input(
        "Aporte mensal (R$)",
        min_value=0.0,
        value=200.0,
        step=50.0
    )

with col3:
    taxa = st.number_input(
        "Taxa mensal (%)",
        min_value=0.0,
        max_value=100.0,
        value=1.0,
        step=0.1
    )

with col4:
    meses = st.number_input(
        "Período (meses)",
        min_value=1,
        max_value=600,
        value=12,
        step=1
    )


# Cálculos financeiros
montante, juros, historico = juros_compostos(
    capital,
    taxa,
    meses,
    aporte
)

total_investido = capital + aporte * meses

st.divider()


# Indicadores financeiros
col1, col2, col3 = st.columns(3)

col1.metric(
    "Total investido",
    formatar_moeda(total_investido),
    border=True
)

col2.metric(
    "Rendimentos",
    formatar_moeda(juros),
    border=True
)

col3.metric(
    "Patrimônio final",
    formatar_moeda(montante),
    border=True
)

st.divider()


# Gráfico de evolução patrimonial
st.subheader("Evolução patrimonial")

df = pd.DataFrame(historico)

fig = px.line(
    df,
    x="Mês",
    y=["Patrimônio", "Total investido"],
    markers=True,
    labels={
        "value": "Valor (R$)",
        "variable": "Indicador"
    },
    color_discrete_sequence=[
        "#10B981",
        "#64748B"
    ]
)

fig.update_layout(
    plot_bgcolor="#0F172A",
    paper_bgcolor="#0F172A",
    font_color="#F8FAFC",
    hovermode="x unified",
    legend_title_text="",
    height=400,
    margin=dict(l=20, r=20, t=20, b=20)
)

fig.update_traces(
    line=dict(width=3)
)

fig.update_xaxes(
    showgrid=False
)

fig.update_yaxes(
    gridcolor="#334155",
    tickprefix="R$ "
)

st.plotly_chart(
    fig,
    width="stretch"
)


# Tabela de detalhamento mensal
st.subheader("Detalhamento mensal")

df_formatado = df.copy()

for coluna in [
    "Total investido",
    "Patrimônio",
    "Rendimentos"
]:
    df_formatado[coluna] = (
        df_formatado[coluna].apply(formatar_moeda)
    )

st.dataframe(
    df_formatado,
    hide_index=True,
    width="stretch"
)


# Aviso sobre a simulação
st.caption(
    "Os resultados são estimativas e não consideram "
    "impostos, inflação ou taxas administrativas."
)