
from pathlib import Path
from textwrap import dedent

import streamlit as st
import pandas as pd
import plotly.express as px

from src.calculos import juros_compostos
from src.formatacao import formatar_moeda
from src.investimentos import pagina_investimentos
from src.pagina_comparador import pagina_comparador
from src.mercado import exibir_indicadores
from src.navegacao import exibir_navegacao


st.set_page_config(
    page_title="FinanceLab",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)


def renderizar_html(conteudo):

    st.html(
        dedent(conteudo).strip()
    )


# ==========================================
# IDENTIDADE VISUAL
# ==========================================

caminho_css = (
    Path(__file__).parent
    / "assets"
    / "style.css"
)

st.html(caminho_css)


renderizar_html(
    """
    <div class="brand">
        finance<span>lab.</span>
    </div>
    """
)


# ==========================================
# NAVEGAÇÃO PRINCIPAL
# ==========================================

pagina = exibir_navegacao()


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

    exibir_indicadores()

    st.divider()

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
            "Simule CDB, LCI, LCA, Tesouro Direto e poupança."
        ),
        (
            "⚖️",
            "Comparador",
            "Compare rentabilidade, impostos e custos."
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

    colunas = st.columns(4)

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
# COMPARADOR
# ==========================================

elif pagina == "Comparador":

    pagina_comparador()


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

    st.write(
        "A proposta é transformar cálculos financeiros "
        "tradicionalmente realizados em planilhas "
        "em ferramentas interativas."
    )

    st.subheader("Ferramentas disponíveis")

    st.markdown(
        """
        - Simulador de renda fixa
        - CDB prefixado, pós-fixado e IPCA+
        - LCI e LCA
        - Tesouro Selic, Prefixado e IPCA+
        - Simulador de poupança
        - Investimentos personalizados
        - Comparador de até 10 investimentos
        - Simulação com aportes mensais
        - Estimativa de IR e IOF por aporte
        - Estimativa de custódia e taxas administrativas
        - Aniversários dos depósitos da poupança
        - Gráficos de patrimônio bruto e líquido
        - Gráficos de composição dos rendimentos
        - Indicadores econômicos do Banco Central
        - Taxas automáticas de CDI, Selic, IPCA e TR
        """
    )

    st.subheader("Qualidade e desenvolvimento")

    st.markdown(
        """
        - Arquitetura modular
        - Testes automatizados com Pytest
        - Relatórios de cobertura de código
        - Integração contínua com GitHub Actions
        - Controle de versões com Git
        - Navegação personalizada e animada
        """
    )

    st.subheader("Tecnologias utilizadas")

    st.markdown(
        """
        - Python
        - Streamlit
        - Pandas
        - Plotly
        - Requests
        - Pytest
        - HTML
        - CSS
        - JavaScript
        - uv
        - Git e GitHub
        - GitHub Actions
        """
    )

    st.subheader("Fonte dos indicadores")

    st.markdown(
        "[Banco Central do Brasil — Dados Abertos]"
        "(https://dadosabertos.bcb.gov.br/)"
    )

    st.subheader("Premissas e limitações")

    st.warning(
        "O FinanceLab possui finalidade educacional. "
        "As projeções utilizam modelos simplificados "
        "e não constituem recomendações de investimento."
    )

    st.markdown(
        """
        - Indicadores econômicos constantes nas projeções.
        - Ausência de marcação a mercado.
        - Custos financeiros estimados.
        - Ausência de análise individual de risco e liquidez.
        - Regras tributárias sujeitas à revisão.
        - Transição tributária de 2027 conforme
          a Lei nº 15.588/2026.
        - Não contempla todas as normas complementares
          e situações tributárias especiais.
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
