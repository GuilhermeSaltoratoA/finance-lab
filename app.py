from pathlib import Path
from textwrap import dedent

import streamlit as st
import pandas as pd
import plotly.express as px

from streamlit_option_menu import option_menu

from src.calculos import juros_compostos
from src.formatacao import formatar_moeda
from src.investimentos import pagina_investimentos


# Configuração da aplicação
st.set_page_config(
    page_title="FinanceLab",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# Renderização de HTML
def renderizar_html(conteudo):
    st.html(dedent(conteudo).strip())


# Carregar CSS
caminho_css = (
    Path(__file__).parent / "assets" / "style.css"
)

st.html(caminho_css)


# Identidade visual
renderizar_html(
    """
    <div class="brand">
        finance<span>lab.</span>
    </div>
    """
)


# Navegação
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

    renderizar_html(
        f"""
        <div class="balance-card">

            <div class="balance-label">
                Patrimônio bruto projetado
            </div>

            <div class="balance-value">
                {formatar_moeda(montante)}
            </div>

            <div class="balance-description">
                Exemplo ilustrativo · 1% a.m. · 12 meses
            </div>

            <div class="balance-details">

                <div>
                    <small>Total investido</small>
                    <strong>
                        {formatar_moeda(total_investido)}
                    </strong>
                </div>

                <div>
                    <small>Rendimentos brutos</small>
                    <strong>
                        + {formatar_moeda(juros)}
                    </strong>
                </div>

            </div>

        </div>
        """
    )

    st.subheader("Ferramentas financeiras")

    ferramentas = [
        (
            "📈",
            "Investimentos",
            "Simule CDB, LCI, LCA e outras taxas."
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

    fig.update_layout(
        paper_bgcolor="#101713",
        plot_bgcolor="#101713",
        font_color="#A5B5A9",
        hovermode="x unified",
        height=300,
        separators=",.",
        margin=dict(
            l=10,
            r=10,
            t=20,
            b=10
        )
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

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.caption(
        "Exemplo de juros compostos com taxa "
        "hipotética, sem impostos ou tarifas."
    )


# ==========================================
# INVESTIMENTOS
# ==========================================

elif pagina == "Investimentos":

    pagina_investimentos()


# ==========================================
# FINANCIAMENTOS
# ==========================================

elif pagina == "Financiamentos":

    st.header("Simulador de financiamentos")

    st.caption(
        "Planeje suas compras e compare "
        "condições de financiamento."
    )

    st.info(
        "Em desenvolvimento. Em breve, "
        "simulações pelos sistemas SAC e Price."
    )


# ==========================================
# JUROS E MULTAS
# ==========================================

elif pagina == "Juros e multas":

    st.header("Calculadora de juros e multas")

    st.caption(
        "Calcule encargos financeiros "
        "sobre pagamentos em atraso."
    )

    st.info(
        "Em desenvolvimento."
    )


# ==========================================
# SOBRE
# ==========================================

elif pagina == "Sobre":

    st.header("Sobre o FinanceLab")

    st.write(
        "O FinanceLab é um projeto pessoal que "
        "une finanças, programação e análise de dados."
    )

    st.subheader("Ferramentas disponíveis")

    st.markdown(
        """
        - Simulador de renda fixa
        - Rentabilidade prefixada
        - Rentabilidade vinculada ao CDI
        - Rentabilidade vinculada ao IPCA
        - Simulação com aportes mensais
        - Estimativa de IR e IOF
        - Gráficos de patrimônio bruto e líquido
        """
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