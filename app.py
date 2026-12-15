from pathlib import Path
from textwrap import dedent

import streamlit as st
import pandas as pd
import plotly.express as px

from streamlit_option_menu import option_menu

from src.calculos import juros_compostos
from src.formatacao import formatar_moeda


# Configuração da aplicação
st.set_page_config(
    page_title="FinanceLab",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# Renderização de componentes HTML
def renderizar_html(conteudo):
    st.html(dedent(conteudo).strip())


# Carregar estilos personalizados
caminho_css = (
    Path(__file__).parent / "assets" / "style.css"
)

st.html(caminho_css)


# Componente de patrimônio
def exibir_patrimonio(montante, investido, juros, descricao):
    renderizar_html(
        f"""
        <div class="balance-card">
            <div class="balance-label">
                Patrimônio projetado
            </div>

            <div class="balance-value">
                {formatar_moeda(montante)}
            </div>

            <div class="balance-description">
                {descricao}
            </div>

            <div class="balance-details">
                <div>
                    <small>Total investido</small>
                    <strong>
                        {formatar_moeda(investido)}
                    </strong>
                </div>

                <div>
                    <small>Rendimentos</small>
                    <strong>
                        + {formatar_moeda(juros)}
                    </strong>
                </div>
            </div>
        </div>
        """
    )


# Personalização dos gráficos
def configurar_grafico(fig, altura=350):
    fig.update_layout(
        paper_bgcolor="#101713",
        plot_bgcolor="#101713",
        font_color="#A5B5A9",
        hovermode="x unified",
        legend_title_text="",
        height=altura,
        margin=dict(
            l=10,
            r=10,
            t=20,
            b=10
        ),
        separators=",."
    )

    fig.update_traces(
        line=dict(width=3)
    )

    fig.update_xaxes(
        showgrid=False,
        title="Meses"
    )

    fig.update_yaxes(
        gridcolor="#304331",
        tickprefix="R$ ",
        title=None
    )

    return fig


# Identidade visual
renderizar_html(
    """
    <div class="brand">
        finance<span>lab.</span>
    </div>
    """
)


# ==========================================
# NAVEGAÇÃO HORIZONTAL
# ==========================================

pagina = option_menu(
    menu_title=None,

    options=[
        "Início",
        "Investimentos",
        "Financiamentos",
        "Juros e multas",
        "Sobre"
    ],

    icons=[
        "house",
        "graph-up-arrow",
        "bank",
        "calculator",
        "info-circle"
    ],

    default_index=0,
    orientation="horizontal",

    styles={
        "container": {
            "padding": "5px",
            "background-color": "#101713"
        },

        "icon": {
            "font-size": "18px",
            "color": "#C5F36B"
        },

        "nav-link": {
            "font-family": "Arial, sans-serif",
            "font-size": "15px",
            "font-weight": "600",
            "letter-spacing": "0.2px",
            "color": "#F5F8F4",
            "border-radius": "10px",
            "padding": "12px",
            "margin": "0px 3px",
            "transition": "all 0.2s ease",
            "--hover-color": "#26352A"
        },

        "nav-link-selected": {
            "background-color": "#C5F36B",
            "color": "#142016",
            "font-weight": "700"
        },

        "nav-link-selected i": {
            "color": "#142016"
        }
    }
)


# ==========================================
# PÁGINA INICIAL
# ==========================================

if pagina == "Início":

    renderizar_html(
        """
        <div class="hero-title">
            Seu futuro financeiro começa aqui.
        </div>

        <div class="hero-description">
            Planeje, simule e entenda suas finanças.
        </div>
        """
    )

    capital = 1000
    aporte = 200
    taxa = 1
    meses = 12

    montante, juros, historico = juros_compostos(
        capital,
        taxa,
        meses,
        aporte
    )

    total_investido = capital + aporte * meses

    exibir_patrimonio(
        montante,
        total_investido,
        juros,
        "Simulação ilustrativa · 12 meses"
    )

    st.subheader("Ferramentas financeiras")

    ferramentas = [
        (
            "📈",
            "Investimentos",
            "Simule o crescimento do seu patrimônio."
        ),
        (
            "🏦",
            "Financiamentos",
            "Planeje suas próximas conquistas."
        ),
        (
            "🧮",
            "Juros e multas",
            "Calcule encargos financeiros."
        )
    ]

    colunas = st.columns(3)

    for coluna, ferramenta in zip(
        colunas,
        ferramentas
    ):
        icone, titulo, descricao = ferramenta

        with coluna:
            renderizar_html(
                f"""
                <div class="tool-card">

                    <div class="tool-icon">
                        {icone}
                    </div>

                    <div class="tool-title">
                        {titulo}
                    </div>

                    <div class="tool-description">
                        {descricao}
                    </div>

                </div>
                """
            )

    st.subheader("Evolução patrimonial")

    df = pd.DataFrame(historico)

    fig = px.area(
        df,
        x="Mês",
        y="Patrimônio",
        color_discrete_sequence=["#C5F36B"]
    )

    fig = configurar_grafico(
        fig,
        altura=300
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.caption(
        "Simulação ilustrativa com taxa constante, "
        "sem impostos, inflação ou tarifas."
    )


# ==========================================
# PÁGINA DE INVESTIMENTOS
# ==========================================

elif pagina == "Investimentos":

    st.header("Simulador de investimentos")

    st.caption(
        "Descubra como seu patrimônio pode "
        "evoluir ao longo do tempo."
    )

    esquerda, direita = st.columns([1, 2])

    with esquerda:

        with st.container(border=True):

            st.subheader("Sua simulação")

            capital = st.number_input(
                "Capital inicial (R$)",
                min_value=0.0,
                value=1000.0,
                step=100.0
            )

            aporte = st.number_input(
                "Aporte mensal (R$)",
                min_value=0.0,
                value=200.0,
                step=50.0
            )

            taxa = st.slider(
                "Taxa mensal (%)",
                min_value=0.0,
                max_value=10.0,
                value=1.0,
                step=0.1
            )

            meses = st.slider(
                "Período (meses)",
                min_value=1,
                max_value=360,
                value=12
            )

    montante, juros, historico = juros_compostos(
        capital,
        taxa,
        meses,
        aporte
    )

    total_investido = capital + aporte * meses

    df = pd.DataFrame(historico)

    with direita:

        exibir_patrimonio(
            montante,
            total_investido,
            juros,
            f"Projeção para {meses} meses"
        )

        st.subheader("Evolução patrimonial")

        fig = px.line(
            df,
            x="Mês",
            y=[
                "Patrimônio",
                "Total investido"
            ],
            color_discrete_sequence=[
                "#C5F36B",
                "#819287"
            ],
            labels={
                "value": "Valor (R$)",
                "variable": "Indicador"
            }
        )

        fig = configurar_grafico(fig)

        st.plotly_chart(
            fig,
            width="stretch"
        )

    with st.expander("Detalhamento mensal"):

        df_formatado = df.copy()

        for coluna in [
            "Total investido",
            "Patrimônio",
            "Rendimentos"
        ]:
            df_formatado[coluna] = (
                df_formatado[coluna].apply(
                    formatar_moeda
                )
            )

        st.dataframe(
            df_formatado,
            hide_index=True,
            width="stretch"
        )

    st.caption(
        "Simulação com taxa constante, sem "
        "impostos, inflação ou tarifas."
    )


# ==========================================
# PÁGINA DE FINANCIAMENTOS
# ==========================================

elif pagina == "Financiamentos":

    st.header("Simulador de financiamentos")

    st.caption(
        "Planeje suas compras e compare "
        "diferentes condições de financiamento."
    )

    st.info(
        "Em desenvolvimento. Em breve, "
        "simulações pelos sistemas SAC e Price."
    )


# ==========================================
# PÁGINA DE JUROS E MULTAS
# ==========================================

elif pagina == "Juros e multas":

    st.header("Calculadora de juros e multas")

    st.caption(
        "Calcule encargos financeiros "
        "sobre pagamentos em atraso."
    )

    st.info(
        "Em desenvolvimento. Em breve, "
        "cálculos de juros e multas por atraso."
    )


# ==========================================
# PÁGINA SOBRE
# ==========================================

elif pagina == "Sobre":

    st.header("Sobre o FinanceLab")

    st.write(
        "O FinanceLab é uma plataforma de "
        "simulações e ferramentas financeiras."
    )

    st.subheader("Objetivo do projeto")

    st.write(
        "Simplificar cálculos financeiros e "
        "auxiliar na análise de diferentes "
        "cenários por meio de ferramentas "
        "interativas."
    )

    st.subheader("Tecnologias utilizadas")

    st.markdown(
        """
        - Python
        - Streamlit
        - Pandas
        - Plotly
        - HTML e CSS
        - Git e GitHub
        """
    )

    st.subheader("Desenvolvedor")

    st.write("Guilherme Alves")

    st.markdown(
        "[Acessar repositório no GitHub]"
        "(https://github.com/GuilhermeSaltoratoA/finance-lab)"
    )


# ==========================================
# RODAPÉ
# ==========================================

renderizar_html(
    """
    <div class="footer">
        FinanceLab © 2026 · Desenvolvido por Guilherme Alves
    </div>
    """
)