
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from src.formatacao import formatar_moeda
from src.mercado import carregar_indicadores, formatar_referencia
from src.renda_fixa import (
    calcular_prefixado,
    calcular_pos_fixado,
    calcular_hibrido,
    simular_renda_fixa
)


MODALIDADES = {
    "CDB pós-fixado": {
        "descricao": "Rentabilidade vinculada a um percentual do CDI.",
        "indexador": "CDI"
    },
    "CDB prefixado": {
        "descricao": "Rentabilidade definida por uma taxa anual fixa.",
        "indexador": "Prefixado"
    },
    "CDB IPCA+": {
        "descricao": "Rentabilidade composta pela inflação e uma taxa real.",
        "indexador": "IPCA"
    },
    "LCI": {
        "descricao": "Letra de Crédito Imobiliário vinculada ao CDI.",
        "indexador": "CDI"
    },
    "LCA": {
        "descricao": "Letra de Crédito do Agronegócio vinculada ao CDI.",
        "indexador": "CDI"
    },
    "Personalizado": {
        "descricao": "Simulação com uma taxa definida pelo usuário.",
        "indexador": "Prefixado"
    }
}


def formatar_percentual(valor):
    return f"{valor:.2f}%".replace(".", ",")


def selecionar_taxa_indicador(chave, modalidade):

    nome = chave.upper()

    origem = st.radio(
        "Origem da taxa",
        [
            "Banco Central — automática",
            "Taxa personalizada"
        ],
        key=f"origem_{modalidade}"
    )

    if origem == "Banco Central — automática":

        if st.button(
            "Atualizar indicador",
            key=f"atualizar_{modalidade}"
        ):
            carregar_indicadores.clear()

        with st.spinner("Consultando Banco Central..."):
            indicadores, _ = carregar_indicadores()

        indicador = indicadores[chave]

        if (
            indicador["disponivel"]
            and indicador["valor"] is not None
        ):

            valor = indicador["valor"]

            st.metric(
                "CDI anualizado"
                if chave == "cdi"
                else "IPCA em 12 meses",
                formatar_percentual(valor)
            )

            st.caption(
                "Fonte: Banco Central — SGS | Referência: "
                + formatar_referencia(
                    indicador["data"],
                    chave
                )
            )

            st.caption(
                "Taxa observada utilizada como premissa constante, "
                "não como previsão de rentabilidade futura."
            )

            return valor

        st.warning(
            f"{nome} indisponível. "
            "Informe uma projeção manual abaixo."
        )

    return st.number_input(
        f"{nome} anual estimado (%)",
        min_value=0.0 if chave == "cdi" else -10.0,
        max_value=100.0,
        value=12.0 if chave == "cdi" else 4.5,
        step=0.1,
        key=f"taxa_manual_{modalidade}"
    )


def exibir_resultado(resultado, modalidade, meses):

    st.html(
        f"""
        <div class="balance-card">

            <div class="balance-label">
                Patrimônio líquido projetado
            </div>

            <div class="balance-value">
                {formatar_moeda(resultado["patrimonio_liquido"])}
            </div>

            <div class="balance-description">
                {modalidade} · {meses} meses
            </div>

            <div class="balance-details">

                <div>
                    <small>Total investido</small>
                    <strong>
                        {formatar_moeda(resultado["total_investido"])}
                    </strong>
                </div>

                <div>
                    <small>Rendimento líquido</small>
                    <strong>
                        {formatar_moeda(resultado["rendimento_liquido"])}
                    </strong>
                </div>

            </div>

        </div>
        """
    )


def exibir_grafico(resultado):

    df = pd.DataFrame(resultado["historico"])

    fig = px.line(
        df,
        x="Mês",
        y=[
            "Patrimônio bruto",
            "Patrimônio líquido",
            "Total investido"
        ],
        color_discrete_sequence=[
            "#60A5FA",
            "#C5F36B",
            "#819287"
        ],
        labels={
            "value": "Valor (R$)",
            "variable": "Indicador"
        }
    )

    fig.update_layout(
        paper_bgcolor="#101713",
        plot_bgcolor="#101713",
        font_color="#A5B5A9",
        hovermode="x unified",
        legend_title_text="",
        height=380,
        separators=",.",
        margin=dict(
            l=10,
            r=10,
            t=20,
            b=10
        ),
        legend=dict(
            orientation="h",
            y=1.12,
            x=0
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


def exibir_tabelas(resultado):

    with st.expander("Evolução mensal"):

        df = pd.DataFrame(
            resultado["historico"]
        )

        colunas = [
            "Mês",
            "Data",
            "Total investido",
            "Patrimônio bruto",
            "Patrimônio líquido",
            "Rendimento líquido",
            "IR",
            "IOF"
        ]

        df = df[colunas].copy()

        df["Data"] = pd.to_datetime(
            df["Data"]
        ).dt.strftime("%d/%m/%Y")

        for coluna in colunas[2:]:

            df[coluna] = df[coluna].apply(
                formatar_moeda
            )

        st.dataframe(
            df,
            hide_index=True,
            width="stretch"
        )

    with st.expander("Tributação por aporte"):

        df = pd.DataFrame(
            resultado["detalhamento_aportes"]
        )

        if df.empty:

            st.info("Nenhuma aplicação realizada.")

            return

        for coluna in [
            "Data da aplicação",
            "Data do resgate"
        ]:

            df[coluna] = pd.to_datetime(
                df[coluna]
            ).dt.strftime("%d/%m/%Y")

        for coluna in [
            "Valor aplicado",
            "Rendimento bruto",
            "IR",
            "IOF",
            "Rendimento líquido"
        ]:

            df[coluna] = df[coluna].apply(
                formatar_moeda
            )

        st.dataframe(
            df,
            hide_index=True,
            width="stretch"
        )


def pagina_investimentos():

    st.header("Simulador de renda fixa")

    st.caption(
        "Explore diferentes modalidades de investimento "
        "e projete seus rendimentos."
    )

    modalidade = st.selectbox(
        "Tipo de investimento",
        list(MODALIDADES.keys())
    )

    produto = MODALIDADES[modalidade]

    st.info(produto["descricao"])

    esquerda, direita = st.columns([1, 2])

    with esquerda:

        with st.container(border=True):

            st.subheader("Sua aplicação")

            capital = st.number_input(
                "Capital inicial (R$)",
                min_value=0.0,
                value=10000.0,
                step=500.0
            )

            aporte = st.number_input(
                "Aporte mensal (R$)",
                min_value=0.0,
                value=0.0,
                step=100.0
            )

            data_inicial = st.date_input(
                "Data da aplicação",
                value=date.today(),
                format="DD/MM/YYYY"
            )

            meses = st.slider(
                "Prazo (meses)",
                min_value=1,
                max_value=360,
                value=12
            )

            st.divider()

            st.subheader("Rentabilidade")

            # Investimentos vinculados ao CDI

            if produto["indexador"] == "CDI":

                cdi = selecionar_taxa_indicador(
                    "cdi",
                    modalidade
                )

                percentual_cdi = st.number_input(
                    "Percentual do CDI (%)",
                    min_value=0.0,
                    max_value=300.0,
                    value=100.0,
                    step=5.0
                )

                taxa_anual = calcular_pos_fixado(
                    cdi,
                    percentual_cdi
                )

            # Investimentos vinculados ao IPCA

            elif produto["indexador"] == "IPCA":

                ipca = selecionar_taxa_indicador(
                    "ipca",
                    modalidade
                )

                taxa_real = st.number_input(
                    "Taxa real anual (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=6.0,
                    step=0.1
                )

                taxa_anual = calcular_hibrido(
                    ipca,
                    taxa_real
                )

            # Investimentos prefixados e personalizados

            else:

                taxa = st.number_input(
                    "Taxa anual (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=12.0,
                    step=0.1
                )

                taxa_anual = calcular_prefixado(
                    taxa
                )

            st.metric(
                "Rentabilidade bruta anual",
                formatar_percentual(taxa_anual)
            )

            st.divider()

            st.subheader("Tributação")

            isento_ir = st.checkbox(
                "Considerar isenção de IR",
                value=modalidade in ["LCI", "LCA"],
                key=f"ir_{modalidade}"
            )

            isento_iof = st.checkbox(
                "Considerar isenção de IOF",
                value=modalidade in ["LCI", "LCA"],
                key=f"iof_{modalidade}"
            )

            st.caption(
                "Premissas tributárias ajustáveis. "
                "Confirme as regras aplicáveis ao título."
            )

    resultado = simular_renda_fixa(
        capital=capital,
        aporte=aporte,
        taxa_anual=taxa_anual,
        meses=meses,
        data_inicial=data_inicial,
        isento_ir=isento_ir,
        isento_iof=isento_iof
    )

    with direita:

        exibir_resultado(
            resultado,
            modalidade,
            meses
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "Patrimônio bruto",
            formatar_moeda(
                resultado["patrimonio_bruto"]
            )
        )

        col2.metric(
            "Rendimento bruto",
            formatar_moeda(
                resultado["rendimento_bruto"]
            )
        )

        col3, col4 = st.columns(2)

        col3.metric(
            "Imposto de Renda",
            formatar_moeda(
                resultado["total_ir"]
            )
        )

        col4.metric(
            "IOF",
            formatar_moeda(
                resultado["total_iof"]
            )
        )

        st.subheader("Evolução patrimonial")

        exibir_grafico(resultado)

    st.subheader("Detalhamento da simulação")

    st.write(
        "Data estimada de resgate:",
        resultado["data_resgate"].strftime(
            "%d/%m/%Y"
        )
    )

    exibir_tabelas(resultado)

    st.caption(
        "Simulação educacional com taxas constantes, "
        "aportes ao final de cada mês e capitalização "
        "mensal equivalente. Não considera carência, "
        "liquidez, vencimentos individuais, tarifas "
        "ou oscilações futuras dos indicadores."
    )
