
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from src.formatacao import formatar_moeda
from src.mercado import (
    carregar_indicadores,
    formatar_referencia
)
from src.renda_fixa import (
    calcular_prefixado,
    calcular_pos_fixado,
    calcular_hibrido,
    simular_renda_fixa,
    adicionar_meses
)
from src.tributacao import identificar_regime_ir


# ==========================================
# BASES LEGAIS
# ==========================================

LEI_IR = (
    "https://www.planalto.gov.br/ccivil_03/"
    "_ato2004-2006/2004/lei/l11033compilado.htm"
)

LEI_2027 = (
    "https://www.planalto.gov.br/ccivil_03/"
    "_ato2023-2026/2026/lei/l15588.htm"
)

DECRETO_IOF = (
    "https://www.planalto.gov.br/ccivil_03/"
    "_ato2007-2010/2007/decreto/d6306compilado.htm"
)

DATA_TRANSICAO = date(2027, 1, 1)


# ==========================================
# MODALIDADES DE INVESTIMENTO
# ==========================================

MODALIDADES = {
    "CDB pós-fixado": {
        "descricao": (
            "Rentabilidade vinculada a um percentual do CDI."
        ),
        "indexador": "CDI"
    },
    "CDB prefixado": {
        "descricao": (
            "Rentabilidade definida por uma taxa anual fixa."
        ),
        "indexador": "Prefixado"
    },
    "CDB IPCA+": {
        "descricao": (
            "Rentabilidade composta pela inflação "
            "e uma taxa real."
        ),
        "indexador": "IPCA"
    },
    "LCI": {
        "descricao": (
            "Letra de Crédito Imobiliário vinculada ao CDI."
        ),
        "indexador": "CDI"
    },
    "LCA": {
        "descricao": (
            "Letra de Crédito do Agronegócio vinculada ao CDI."
        ),
        "indexador": "CDI"
    },
    "Personalizado": {
        "descricao": (
            "Simulação com rentabilidade e tributação "
            "definidas pelo usuário."
        ),
        "indexador": "Prefixado"
    }
}


# ==========================================
# FORMATAÇÃO
# ==========================================

def formatar_percentual(valor):

    return f"{valor:.2f}%".replace(".", ",")


# ==========================================
# INDICADORES ECONÔMICOS
# ==========================================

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
                "Taxa observada utilizada como premissa "
                "constante, não como previsão de "
                "rentabilidade futura."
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


# ==========================================
# CONFIGURAÇÃO TRIBUTÁRIA
# ==========================================

def configurar_tributacao(
    modalidade,
    data_inicial,
    meses,
    aporte
):

    st.subheader("Tributação")

    configuracao = {
        "modalidade": modalidade,
        "isento_ir": False,
        "isento_iof": False,
        "aliquota_ir_fixa": None,
        "data_emissao": None,
        "data_integralizacao": None
    }

    # ======================================
    # LCI E LCA
    # ======================================

    if modalidade in ["LCI", "LCA"]:

        st.caption(
            "Regime tributário identificado automaticamente "
            "para investidores pessoas físicas."
        )

        origem_titulo = st.radio(
            "Origem do título inicial",
            [
                "Nova emissão",
                "Mercado secundário"
            ],
            key=f"origem_titulo_{modalidade}"
        )

        if origem_titulo == "Nova emissão":

            data_emissao = data_inicial
            data_integralizacao = data_inicial

            st.caption(
                "Considera emissão e integralização "
                "na data da aplicação."
            )

        else:

            data_emissao = st.date_input(
                "Data de emissão do título",
                value=data_inicial,
                max_value=data_inicial,
                format="DD/MM/YYYY",
                key=f"emissao_{modalidade}"
            )

            data_integralizacao = st.date_input(
                "Data de integralização do título",
                value=data_inicial,
                min_value=data_emissao,
                max_value=data_inicial,
                format="DD/MM/YYYY",
                key=f"integralizacao_{modalidade}"
            )

            st.caption(
                "Informe as datas originais do título, "
                "não apenas a data da sua aquisição."
            )

        try:

            regime = identificar_regime_ir(
                modalidade=modalidade,
                data_emissao=data_emissao,
                data_integralizacao=data_integralizacao
            )

        except ValueError as erro:

            st.error(str(erro))

            return None

        configuracao["data_emissao"] = data_emissao

        configuracao["data_integralizacao"] = (
            data_integralizacao
        )

        # Premissa simplificada de IOF para LCI e LCA.

        configuracao["isento_iof"] = True

        if regime["regime"] == "isento":

            st.metric(
                "IR da aplicação inicial",
                "0,00%"
            )

            st.success(
                "Título enquadrado no regime anterior."
            )

        else:

            st.metric(
                "IR da aplicação inicial",
                formatar_percentual(
                    regime["aliquota_fixa"]
                )
            )

            st.info(
                "Título enquadrado no novo regime "
                "tributário de 2027."
            )

        st.caption(regime["descricao"])

        st.markdown(
            f"[{regime['base_legal']}]({LEI_2027})"
        )

        data_resgate = adicionar_meses(
            data_inicial,
            meses
        )

        if (
            aporte > 0
            and data_resgate >= DATA_TRANSICAO
        ):

            st.info(
                "Os aportes mensais são considerados "
                "novas emissões. Cada aplicação terá "
                "seu próprio regime tributário."
            )

        st.caption(
            "IOF: considerado zero nesta simulação. "
            "Não são modeladas operações excepcionais "
            "de resgate antecipado."
        )

        st.caption(
            "A simulação não verifica os prazos mínimos "
            "de vencimento, carência ou liquidez do título."
        )

    # ======================================
    # CDB
    # ======================================

    elif modalidade.startswith("CDB"):

        st.metric(
            "Regime de Imposto de Renda",
            "Regressivo"
        )

        st.caption(
            "O IR é calculado individualmente conforme "
            "o prazo de cada aplicação."
        )

        with st.expander("Tabela regressiva de IR"):

            tabela = pd.DataFrame({
                "Prazo": [
                    "Até 180 dias",
                    "181 a 360 dias",
                    "361 a 720 dias",
                    "Acima de 720 dias"
                ],
                "Alíquota": [
                    "22,5%",
                    "20,0%",
                    "17,5%",
                    "15,0%"
                ]
            })

            st.dataframe(
                tabela,
                hide_index=True,
                width="stretch"
            )

            st.markdown(
                f"[Lei nº 11.033/2004]({LEI_IR})"
            )

        st.caption(
            "IOF regressivo sobre os rendimentos "
            "nos primeiros 30 dias, quando aplicável."
        )

        st.markdown(
            f"[Decreto nº 6.306/2007]({DECRETO_IOF})"
        )

    # ======================================
    # INVESTIMENTO PERSONALIZADO
    # ======================================

    else:

        st.caption(
            "Configure as premissas tributárias "
            "da sua simulação."
        )

        regime_personalizado = st.selectbox(
            "Regime de Imposto de Renda",
            [
                "Tabela regressiva",
                "Alíquota fixa",
                "Isento"
            ],
            key="regime_personalizado"
        )

        if regime_personalizado == "Isento":

            configuracao["isento_ir"] = True

        elif regime_personalizado == "Alíquota fixa":

            configuracao["aliquota_ir_fixa"] = (
                st.number_input(
                    "Alíquota de IR (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=5.0,
                    step=0.5,
                    key="aliquota_personalizada"
                )
            )

        configuracao["isento_iof"] = st.checkbox(
            "Considerar isenção de IOF",
            value=False,
            key="iof_personalizado"
        )

        st.caption(
            "As alíquotas informadas são premissas "
            "personalizadas e não representam "
            "necessariamente um regime legal."
        )

    return configuracao


# ==========================================
# CARTÃO DE RESULTADO
# ==========================================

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


# ==========================================
# RESUMO TRIBUTÁRIO
# ==========================================

def exibir_resumo_tributario(resultado):

    regimes = resultado.get(
        "regimes_tributarios",
        []
    )

    if not regimes:
        return

    nomes = {
        "isento": "Isento",
        "fixo": "Alíquota fixa",
        "regressivo": "Tabela regressiva"
    }

    descricao = " + ".join(
        nomes.get(regime, regime)
        for regime in regimes
    )

    st.caption(
        f"Regimes tributários aplicados: {descricao}"
    )

    if len(regimes) > 1:

        st.info(
            "A simulação contém aplicações com regimes "
            "tributários diferentes. Consulte o "
            "detalhamento por aporte."
        )


# ==========================================
# GRÁFICO DE EVOLUÇÃO PATRIMONIAL
# ==========================================

def exibir_grafico(resultado):

    df = pd.DataFrame(
        resultado["historico"]
    )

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


# ==========================================
# TABELAS DE DETALHAMENTO
# ==========================================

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

        if "Alíquota IR (%)" in df.columns:

            df["Alíquota IR (%)"] = (
                df["Alíquota IR (%)"].apply(
                    formatar_percentual
                )
            )

        if "Regime IR" in df.columns:

            df["Regime IR"] = df["Regime IR"].replace({
                "isento": "Isento",
                "fixo": "Alíquota fixa",
                "regressivo": "Regressivo"
            })

        st.dataframe(
            df,
            hide_index=True,
            width="stretch"
        )

        st.caption(
            "Os impostos apresentados correspondem "
            "à estimativa de tributação no resgate "
            "final de cada aplicação."
        )


# ==========================================
# BASES LEGAIS E LIMITAÇÕES
# ==========================================

def exibir_bases_legais():

    with st.expander("Legislação e premissas tributárias"):

        st.markdown(
            f"""
            **Imposto de Renda regressivo**

            [Lei nº 11.033/2004]({LEI_IR})

            **IOF sobre aplicações financeiras**

            [Decreto nº 6.306/2007]({DECRETO_IOF})

            **Tributação de LCI e LCA a partir de 2027**

            [Lei nº 15.588/2026]({LEI_2027})

            - Art. 36: alíquota de IR de 5%.
            - Art. 38: regras de transição.
            - Art. 40: início da produção de efeitos.
            """
        )

        st.caption(
            "Referências consultadas em 17/12/2026."
        )

        st.warning(
            "O FinanceLab possui finalidade educacional. "
            "As regras tributárias são representadas "
            "por um modelo simplificado e não substituem "
            "a análise das condições contratuais "
            "ou a orientação profissional."
        )


# ==========================================
# PÁGINA DE INVESTIMENTOS
# ==========================================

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

            # Investimentos prefixados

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

            configuracao_tributaria = (
                configurar_tributacao(
                    modalidade=modalidade,
                    data_inicial=data_inicial,
                    meses=meses,
                    aporte=aporte
                )
            )

    if configuracao_tributaria is None:
        return

    # ======================================
    # EXECUÇÃO DA SIMULAÇÃO
    # ======================================

    try:

        resultado = simular_renda_fixa(
            capital=capital,
            aporte=aporte,
            taxa_anual=taxa_anual,
            meses=meses,
            data_inicial=data_inicial,
            **configuracao_tributaria
        )

    except ValueError as erro:

        with direita:

            st.error(
                f"Não foi possível realizar a simulação: {erro}"
            )

        return

    # ======================================
    # EXIBIÇÃO DOS RESULTADOS
    # ======================================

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

        exibir_resumo_tributario(resultado)

        st.subheader("Evolução patrimonial")

        exibir_grafico(resultado)

    # ======================================
    # DETALHAMENTO
    # ======================================

    st.subheader("Detalhamento da simulação")

    st.write(
        "Data estimada de resgate:",
        resultado["data_resgate"].strftime(
            "%d/%m/%Y"
        )
    )

    exibir_tabelas(resultado)

    exibir_bases_legais()

    st.caption(
        "Simulação educacional para pessoas físicas, "
        "com taxas constantes, aportes ao final de "
        "cada mês e capitalização mensal equivalente. "
        "Não considera carência, liquidez, vencimentos "
        "individuais, tarifas, tributação mínima anual "
        "de altas rendas ou oscilações futuras "
        "dos indicadores."
    )
