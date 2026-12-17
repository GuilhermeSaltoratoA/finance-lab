
from datetime import date
from html import escape

import pandas as pd
import plotly.express as px
import streamlit as st

from src.comparador import (
    MODALIDADES_COMPARADOR,
    comparar_investimentos
)

from src.formatacao import formatar_moeda

from src.mercado import (
    carregar_indicadores,
    formatar_referencia
)


# ==========================================
# IDENTIDADE VISUAL
# ==========================================

CORES = [
    "#C5F36B",
    "#60A5FA",
    "#FBBF24",
    "#A78BFA",
    "#F87171",
    "#2DD4BF",
    "#FB923C",
    "#F472B6",
    "#818CF8",
    "#94A3B8"
]


def formatar_percentual(valor):

    return f"{valor:.2f}%".replace(".", ",")


# ==========================================
# INDICADORES ECONÔMICOS
# ==========================================

def configurar_indicadores():

    with st.expander("Indicadores econômicos", expanded=False):

        origem = st.radio(
            "Origem dos indicadores",
            [
                "Banco Central — automática",
                "Taxas personalizadas"
            ],
            key="comparador_origem"
        )

        configuracoes = {
            "cdi": ("CDI anualizado", 12.0, 0.0),
            "selic": ("Meta Selic anual", 12.0, 0.0),
            "ipca": ("IPCA em 12 meses", 4.5, -10.0),
            "tr": ("TR mensal", 0.169, 0.0)
        }

        indicadores = {}

        if origem == "Banco Central — automática":

            if st.button(
                "Atualizar indicadores",
                key="comparador_atualizar",
                icon=":material/refresh:"
            ):
                carregar_indicadores.clear()

            with st.spinner("Consultando Banco Central..."):

                indicadores, _ = carregar_indicadores()

        valores = {}

        colunas = st.columns(4)

        for coluna, (chave, config) in zip(
            colunas,
            configuracoes.items()
        ):

            titulo, padrao, minimo = config

            indicador = indicadores.get(chave, {})

            with coluna:

                if (
                    indicador.get("disponivel")
                    and indicador.get("valor") is not None
                ):

                    valor = indicador["valor"]

                    casas = 4 if chave == "tr" else 2

                    st.metric(
                        titulo,
                        f"{valor:.{casas}f}%".replace(".", ",")
                    )

                    st.caption(
                        "Ref. " + formatar_referencia(
                            indicador["data"],
                            chave
                        )
                    )

                else:

                    if origem == "Banco Central — automática":

                        st.caption("Indicador indisponível.")

                    valor = st.number_input(
                        f"{titulo} (%)",
                        min_value=minimo,
                        max_value=100.0,
                        value=padrao,
                        step=0.001 if chave == "tr" else 0.1,
                        format="%.4f" if chave == "tr" else "%.2f",
                        key=f"comparador_indicador_{chave}"
                    )

                valores[chave] = valor

        st.caption(
            "Indicadores compartilhados entre os investimentos "
            "e mantidos constantes durante a projeção."
        )

    return valores


# ==========================================
# CONFIGURAÇÃO DOS INVESTIMENTOS
# ==========================================

def configurar_investimento(indice, indicadores, data_inicial):

    prefixo = f"comparador_{indice}"

    modalidades_padrao = [
        "CDB pós-fixado",
        "Tesouro Selic",
        "Poupança"
    ]

    padrao = modalidades_padrao[
        indice % len(modalidades_padrao)
    ]

    with st.container(border=True):

        st.markdown(f"**Investimento {indice + 1:02d}**")

        modalidade = st.selectbox(
            "Modalidade",
            MODALIDADES_COMPARADOR,
            index=MODALIDADES_COMPARADOR.index(padrao),
            key=f"{prefixo}_modalidade"
        )

        nome = st.text_input(
            "Nome para identificação",
            value=f"Investimento {indice + 1}",
            key=f"{prefixo}_nome"
        )

        investimento = {
            "nome": nome,
            "modalidade": modalidade
        }

        # CDI

        if modalidade in (
            "CDB pós-fixado",
            "LCI",
            "LCA"
        ):

            investimento["cdi_anual"] = indicadores["cdi"]

            investimento["percentual_cdi"] = st.number_input(
                "Percentual do CDI (%)",
                min_value=0.0,
                max_value=300.0,
                value=100.0,
                step=5.0,
                key=f"{prefixo}_cdi"
            )

        # IPCA+

        elif modalidade in (
            "CDB IPCA+",
            "Tesouro IPCA+"
        ):

            investimento["ipca_anual"] = indicadores["ipca"]

            investimento["taxa_real"] = st.number_input(
                "Taxa real anual (%)",
                min_value=0.0,
                max_value=100.0,
                value=6.0,
                step=0.1,
                key=f"{prefixo}_taxa_real"
            )

        # Tesouro Selic

        elif modalidade == "Tesouro Selic":

            investimento["selic_anual"] = indicadores["selic"]

            investimento["taxa_adicional"] = st.number_input(
                "Taxa adicional anual (%)",
                min_value=-5.0,
                max_value=10.0,
                value=0.0,
                step=0.01,
                key=f"{prefixo}_adicional"
            )

            investimento["saldo_selic_externo"] = st.number_input(
                "Saldo externo de Tesouro Selic (R$)",
                min_value=0.0,
                value=0.0,
                step=500.0,
                key=f"{prefixo}_saldo_externo"
            )

        # Poupança

        elif modalidade == "Poupança":

            investimento["selic_anual"] = indicadores["selic"]
            investimento["tr_mensal"] = indicadores["tr"]

            st.caption(
                "Rentabilidade calculada automaticamente "
                "conforme a Selic e a TR."
            )

        # Prefixados e personalizado

        else:

            investimento["taxa_anual"] = st.number_input(
                "Rentabilidade anual (%)",
                min_value=0.0,
                max_value=100.0,
                value=12.0,
                step=0.1,
                key=f"{prefixo}_taxa_anual"
            )

        # Custos do Tesouro

        if modalidade.startswith("Tesouro"):

            investimento["taxa_administrativa"] = (
                st.number_input(
                    "Taxa administrativa anual (%)",
                    min_value=0.0,
                    max_value=10.0,
                    value=0.0,
                    step=0.05,
                    key=f"{prefixo}_administracao"
                )
            )

            st.caption("Custódia B3 considerada no cálculo.")

        # Transição tributária

        if modalidade in ("LCI", "LCA"):

            st.info(
                "Tributação conforme a Lei nº 15.588/2026, "
                "considerando as datas de emissão "
                "e integralização do título."
            )

            st.markdown(
                "[Consultar legislação oficial](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2026/lei/l15588.htm)"
            )

            origem = st.radio(
                "Origem do título inicial",
                ["Nova emissão", "Mercado secundário"],
                key=f"{prefixo}_origem_titulo"
            )

            if origem == "Mercado secundário":

                emissao = st.date_input(
                    "Data de emissão",
                    value=data_inicial,
                    max_value=data_inicial,
                    format="DD/MM/YYYY",
                    key=f"{prefixo}_emissao"
                )

                integralizacao = st.date_input(
                    "Data de integralização",
                    value=data_inicial,
                    min_value=emissao,
                    max_value=data_inicial,
                    format="DD/MM/YYYY",
                    key=f"{prefixo}_integralizacao"
                )

                investimento["data_emissao"] = emissao

                investimento["data_integralizacao"] = (
                    integralizacao
                )

        # Tributação personalizada

        if modalidade == "Personalizado":

            regime = st.selectbox(
                "Regime de Imposto de Renda",
                [
                    "Tabela regressiva",
                    "Alíquota fixa",
                    "Isento"
                ],
                key=f"{prefixo}_regime"
            )

            investimento["isento_ir"] = regime == "Isento"

            if regime == "Alíquota fixa":

                investimento["aliquota_ir_fixa"] = (
                    st.number_input(
                        "Alíquota de IR (%)",
                        min_value=0.0,
                        max_value=100.0,
                        value=5.0,
                        step=0.5,
                        key=f"{prefixo}_aliquota"
                    )
                )

            investimento["isento_iof"] = st.checkbox(
                "Considerar isenção de IOF",
                key=f"{prefixo}_iof"
            )

    return investimento


# ==========================================
# RESULTADO PRINCIPAL
# ==========================================

def exibir_maior_resultado(resultado):

    maior = resultado["maior_resultado"]

    lideres = ", ".join(
        escape(nome)
        for nome in resultado["lideres"]
    )

    st.html(
        f"""
        <div class="balance-card">

            <div class="balance-label">
                Maior patrimônio líquido simulado
            </div>

            <div class="balance-value">
                {formatar_moeda(maior["patrimonio_liquido"])}
            </div>

            <div class="balance-description">
                {lideres}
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
                        {formatar_moeda(maior["rendimento_liquido"])}
                    </strong>
                </div>

            </div>

        </div>
        """
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Investimentos comparados",
        resultado["quantidade_investimentos"]
    )

    col2.metric(
        "Diferença patrimonial",
        formatar_moeda(
            resultado["diferenca_patrimonial"]
        )
    )

    col3.metric(
        "Data de resgate",
        resultado["data_resgate"].strftime("%d/%m/%Y")
    )


# ==========================================
# CLASSIFICAÇÃO VISUAL
# ==========================================

def exibir_classificacao(resultado):

    st.subheader("Classificação dos investimentos")

    classificacao = resultado["classificacao"]

    for item in classificacao:

        with st.container(border=True):

            esquerda, direita = st.columns([2, 1])

            with esquerda:

                st.markdown(
                    f"**{item['posicao']:02d} — "
                    f"{escape(item['nome'])}**"
                )

                st.caption(item["modalidade"])

            with direita:

                st.metric(
                    "Patrimônio líquido",
                    formatar_moeda(
                        item["patrimonio_liquido"]
                    )
                )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Taxa bruta anual",
                formatar_percentual(
                    item["taxa_anual"]
                )
            )

            col2.metric(
                "Rendimento líquido",
                formatar_moeda(
                    item["rendimento_liquido"]
                )
            )

            col3.metric(
                "Retorno sobre aportes",
                formatar_percentual(
                    item["retorno_sobre_capital_investido"]
                )
            )

            if item["transicao_tributaria"]:

                st.caption(
                    "Resultado sujeito às regras de transição tributária."
                )

    st.caption(
        "O retorno sobre o capital investido não "
        "representa uma taxa anualizada quando "
        "existem aportes mensais."
    )


# ==========================================
# ESTILO DOS GRÁFICOS
# ==========================================

def configurar_grafico(fig, altura=400):

    fig.update_layout(
        paper_bgcolor="#101713",
        plot_bgcolor="#101713",
        font_color="#A5B5A9",
        height=altura,
        separators=",.",
        legend_title_text="",
        margin=dict(
            l=10,
            r=10,
            t=20,
            b=10
        )
    )

    return fig


# ==========================================
# EVOLUÇÃO PATRIMONIAL
# ==========================================

def exibir_evolucao(resultado):

    st.subheader("Evolução patrimonial")

    df = pd.DataFrame(resultado["historico"])

    indicador = st.radio(
        "Indicador do gráfico",
        [
            "Patrimônio líquido",
            "Patrimônio bruto",
            "Rendimento líquido"
        ],
        horizontal=True,
        key="comparador_indicador_grafico"
    )

    fig = px.line(
        df,
        x="Mês",
        y=indicador,
        color="Investimento",
        color_discrete_sequence=CORES
    )

    configurar_grafico(fig)

    fig.update_layout(
        hovermode="x unified",
        legend=dict(
            orientation="h",
            y=-0.2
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
        width="stretch",
        key="comparador_evolucao"
    )


# ==========================================
# COMPARAÇÃO DE RENDIMENTOS
# ==========================================

def exibir_rendimentos(resultado):

    st.subheader("Comparação dos rendimentos")

    df = pd.DataFrame(
        resultado["classificacao"]
    )

    fig = px.bar(
        df,
        x="rendimento_liquido",
        y="nome",
        orientation="h",
        color="nome",
        color_discrete_sequence=CORES,
        labels={
            "nome": "Investimento",
            "rendimento_liquido": "Rendimento líquido"
        }
    )

    configurar_grafico(
        fig,
        altura=max(280, len(df) * 55 + 80)
    )

    fig.update_layout(
        showlegend=False
    )

    fig.update_yaxes(
        autorange="reversed",
        title=None
    )

    fig.update_xaxes(
        gridcolor="#304331",
        tickprefix="R$ "
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="comparador_rendimentos"
    )


# ==========================================
# COMPARAÇÃO DE IMPOSTOS E CUSTOS
# ==========================================

def exibir_descontos(resultado):

    st.subheader("Impostos e custos")

    df = pd.DataFrame(
        resultado["classificacao"]
    )

    df = df.rename(columns={
        "nome": "Investimento",
        "total_ir": "Imposto de Renda",
        "total_iof": "IOF",
        "total_custos": "Custos e taxas"
    })

    fig = px.bar(
        df,
        x="Investimento",
        y=[
            "Imposto de Renda",
            "IOF",
            "Custos e taxas"
        ],
        barmode="stack",
        color_discrete_sequence=[
            "#60A5FA",
            "#F87171",
            "#EAB308"
        ],
        labels={
            "value": "Valor (R$)",
            "variable": "Desconto"
        }
    )

    configurar_grafico(fig, altura=350)

    fig.update_yaxes(
        gridcolor="#304331",
        tickprefix="R$ "
    )

    st.plotly_chart(
        fig,
        width="stretch",
        key="comparador_descontos"
    )


# ==========================================
# TABELA COMPARATIVA
# ==========================================

def exibir_tabela(resultado):

    st.subheader("Resumo comparativo")

    df = pd.DataFrame(
        resultado["classificacao"]
    )

    colunas = {
        "posicao": "Posição",
        "nome": "Investimento",
        "modalidade": "Modalidade",
        "taxa_anual": "Taxa bruta anual",
        "total_investido": "Total investido",
        "patrimonio_bruto": "Patrimônio bruto",
        "patrimonio_liquido": "Patrimônio líquido",
        "rendimento_liquido": "Rendimento líquido",
        "total_ir": "IR",
        "total_iof": "IOF",
        "total_custos": "Custos",
        "total_descontos": "Total de descontos",
        "retorno_sobre_capital_investido": "Retorno acumulado",
        "diferenca_para_maior_resultado": "Diferença para o líder"
    }

    df = df[list(colunas)].rename(
        columns=colunas
    )

    monetarias = [
        "Total investido",
        "Patrimônio bruto",
        "Patrimônio líquido",
        "Rendimento líquido",
        "IR",
        "IOF",
        "Custos",
        "Total de descontos",
        "Diferença para o líder"
    ]

    for coluna in monetarias:

        df[coluna] = df[coluna].apply(
            formatar_moeda
        )

    for coluna in [
        "Taxa bruta anual",
        "Retorno acumulado"
    ]:

        df[coluna] = df[coluna].apply(
            formatar_percentual
        )

    st.dataframe(
        df,
        hide_index=True,
        width="stretch"
    )


# ==========================================
# PÁGINA PRINCIPAL
# ==========================================

def pagina_comparador():

    st.header("Comparador de investimentos")

    st.caption(
        "Compare diferentes aplicações financeiras "
        "utilizando as mesmas condições de investimento."
    )

    with st.container(border=True):

        st.subheader("Sua aplicação")

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            capital = st.number_input(
                "Capital inicial (R$)",
                min_value=0.0,
                value=10000.0,
                step=500.0,
                key="comparador_capital"
            )

        with col2:

            aporte = st.number_input(
                "Aporte mensal (R$)",
                min_value=0.0,
                value=500.0,
                step=100.0,
                key="comparador_aporte"
            )

        with col3:

            meses = st.number_input(
                "Prazo (meses)",
                min_value=1,
                max_value=360,
                value=12,
                step=1,
                key="comparador_meses"
            )

        with col4:

            data_inicial = st.date_input(
                "Data da aplicação",
                value=date.today(),
                format="DD/MM/YYYY",
                key="comparador_data"
            )

    indicadores = configurar_indicadores()

    st.subheader("Investimentos")

    quantidade = st.slider(
        "Quantidade de investimentos",
        min_value=2,
        max_value=10,
        value=3,
        key="comparador_quantidade"
    )

    investimentos = []

    for inicio in range(0, quantidade, 3):

        total_colunas = min(
            3,
            quantidade - inicio
        )

        colunas = st.columns(total_colunas)

        for deslocamento, coluna in enumerate(colunas):

            indice = inicio + deslocamento

            with coluna:

                investimento = configurar_investimento(
                    indice,
                    indicadores,
                    data_inicial
                )

                investimentos.append(investimento)

    st.divider()

    try:

        resultado = comparar_investimentos(
            investimentos=investimentos,
            capital=capital,
            aporte=aporte,
            meses=meses,
            data_inicial=data_inicial
        )

    except (ValueError, OverflowError) as erro:

        st.error(
            f"Não foi possível realizar a comparação: {erro}"
        )

        return

    if resultado["possui_transicao_tributaria"]:

        st.info(
            "A comparação considera as regras de "
            "transição tributária de LCI e LCA. "
            "Consulte as condições de cada título."
        )

    exibir_maior_resultado(resultado)

    exibir_classificacao(resultado)

    exibir_evolucao(resultado)

    esquerda, direita = st.columns(2)

    with esquerda:

        exibir_rendimentos(resultado)

    with direita:

        exibir_descontos(resultado)

    exibir_tabela(resultado)

    with st.expander("Premissas e limitações"):

        st.markdown("""
        - Capital, aportes e prazo iguais para todos.
        - Aportes realizados ao final de cada período mensal.
        - Indicadores econômicos constantes.
        - Tributação calculada individualmente por aporte.
        - Custódia do Tesouro estimada mensalmente.
        - Poupança remunerada por aniversários completos.
        - Sem marcação a mercado.
        - Sem análise de risco, liquidez ou carência.
        - Classificação baseada no patrimônio líquido simulado.
        """)

    st.caption(
        "Simulação educacional. Os resultados não "
        "constituem recomendações de investimento."
    )
