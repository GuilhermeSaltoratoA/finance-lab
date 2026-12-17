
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

from src.poupanca import (
    identificar_regra_poupanca,
    calcular_rentabilidade_poupanca,
    calcular_rentabilidade_anual_poupanca,
    simular_poupanca
)

from src.tesouro_direto import (
    MODALIDADES_TESOURO,
    TAXA_CUSTODIA_B3,
    LIMITE_ISENCAO_SELIC,
    calcular_tesouro_selic,
    calcular_tesouro_prefixado,
    calcular_tesouro_ipca,
    simular_tesouro_direto
)


# ==========================================
# REFERÊNCIAS
# ==========================================

LEI_IR = (
    "https://www.planalto.gov.br/ccivil_03/"
    "_ato2004-2006/2004/lei/l11033compilado.htm"
)

DECRETO_IOF = (
    "https://www.planalto.gov.br/ccivil_03/"
    "_ato2007-2010/2007/decreto/d6306compilado.htm"
)

SITE_TESOURO = "https://www.tesourodireto.com.br/"

LEI_TRIBUTACAO_2027 = "https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2026/lei/l15588.htm"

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
    "Tesouro Selic": {
        "descricao": (
            "Título público federal com rentabilidade "
            "vinculada à taxa Selic."
        ),
        "indexador": "Selic"
    },
    "Tesouro Prefixado": {
        "descricao": (
            "Título público federal com rentabilidade "
            "prefixada contratada na aplicação."
        ),
        "indexador": "Prefixado"
    },
    "Tesouro IPCA+": {
        "descricao": (
            "Título público federal com rentabilidade "
            "vinculada à inflação e a uma taxa real."
        ),
        "indexador": "IPCA"
    },
    "Poupança": {
        "descricao": (
            "Aplicação com remuneração vinculada "
            "à Selic e à Taxa Referencial (TR)."
        ),
        "indexador": "Poupança"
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

    configuracoes = {
        "cdi": {
            "nome": "CDI",
            "titulo": "CDI anualizado",
            "padrao": 12.0,
            "minimo": 0.0
        },
        "ipca": {
            "nome": "IPCA",
            "titulo": "IPCA em 12 meses",
            "padrao": 4.5,
            "minimo": -10.0
        },
        "tr": {
            "nome": "TR",
            "titulo": "TR mensal",
            "padrao": 0.169,
            "minimo": 0.0
        },
        "selic": {
            "nome": "Selic",
            "titulo": "Meta Selic anual",
            "padrao": 12.0,
            "minimo": 0.0
        }
    }

    config = configuracoes[chave]

    origem = st.radio(
        "Origem da taxa",
        [
            "Banco Central — automática",
            "Taxa personalizada"
        ],
        key=f"origem_{modalidade}_{chave}"
    )

    if origem == "Banco Central — automática":

        if st.button(
            "Atualizar indicador",
            key=f"atualizar_{modalidade}_{chave}"
        ):
            carregar_indicadores.clear()

        with st.spinner("Consultando Banco Central..."):

            indicadores, _ = carregar_indicadores()

        indicador = indicadores.get(chave, {
            "disponivel": False,
            "valor": None,
            "data": None
        })

        if (
            indicador["disponivel"]
            and indicador["valor"] is not None
        ):

            valor = indicador["valor"]

            st.metric(
                config["titulo"],
                (
                    f"{valor:.4f}%".replace(".", ",")
                    if chave == "tr"
                    else formatar_percentual(valor)
                )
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
            f"{config['nome']} indisponível. "
            "Informe uma projeção manual abaixo."
        )

    return st.number_input(
        (
            "TR mensal estimada (%)"
            if chave == "tr"
            else f"{config['nome']} anual estimado (%)"
        ),
        min_value=config["minimo"],
        max_value=100.0,
        value=config["padrao"],
        step=0.001 if chave == "tr" else 0.1,
        format="%.4f" if chave == "tr" else "%.2f",
        key=f"taxa_manual_{modalidade}_{chave}"
    )


# ==========================================
# CONFIGURAÇÃO DA RENTABILIDADE
# ==========================================

def configurar_rentabilidade_poupanca():

    st.subheader("Rentabilidade")

    st.markdown("**Meta Selic**")

    selic = selecionar_taxa_indicador(
        "selic",
        "Poupança"
    )

    st.markdown("**Taxa Referencial**")

    tr = selecionar_taxa_indicador(
        "tr",
        "Poupança"
    )

    regra = identificar_regra_poupanca(selic)

    taxa_mensal = calcular_rentabilidade_poupanca(
        selic,
        tr
    )

    taxa_anual = calcular_rentabilidade_anual_poupanca(
        selic,
        tr
    )

    st.info(regra["descricao"])

    st.metric(
        "Rentabilidade mensal",
        f"{taxa_mensal:.4f}%".replace(".", ",")
    )

    st.metric(
        "Rentabilidade anual equivalente",
        formatar_percentual(taxa_anual)
    )

    st.caption(
        "O rendimento é creditado somente após "
        "cada aniversário completo do depósito."
    )

    st.caption(
        "Selic e TR são mantidas constantes "
        "durante a projeção."
    )

    return {
        "selic_anual": selic,
        "tr_mensal": tr
    }


def configurar_rentabilidade(modalidade):

    st.subheader("Rentabilidade")

    produto = MODALIDADES[modalidade]

    # Tesouro Selic

    if modalidade == "Tesouro Selic":

        selic = selecionar_taxa_indicador(
            "selic",
            modalidade
        )

        taxa_adicional = st.number_input(
            "Taxa adicional anual (%)",
            min_value=-5.0,
            max_value=10.0,
            value=0.0,
            step=0.01,
            format="%.2f",
            key="adicional_tesouro_selic"
        )

        st.caption(
            "Informe o adicional ou deságio do título. "
            "A meta Selic é utilizada como aproximação "
            "da rentabilidade futura."
        )

        taxa_anual = calcular_tesouro_selic(
            selic,
            taxa_adicional
        )

    # Investimentos vinculados ao CDI

    elif produto["indexador"] == "CDI":

        cdi = selecionar_taxa_indicador(
            "cdi",
            modalidade
        )

        percentual_cdi = st.number_input(
            "Percentual do CDI (%)",
            min_value=0.0,
            max_value=300.0,
            value=100.0,
            step=5.0,
            key=f"percentual_cdi_{modalidade}"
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
            step=0.1,
            key=f"taxa_real_{modalidade}"
        )

        if modalidade == "Tesouro IPCA+":

            taxa_anual = calcular_tesouro_ipca(
                ipca,
                taxa_real
            )

        else:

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
            step=0.1,
            key=f"taxa_prefixada_{modalidade}"
        )

        if modalidade == "Tesouro Prefixado":

            taxa_anual = calcular_tesouro_prefixado(
                taxa
            )

        else:

            taxa_anual = calcular_prefixado(
                taxa
            )

    st.metric(
        "Rentabilidade bruta anual",
        formatar_percentual(taxa_anual)
    )

    return taxa_anual


# ==========================================
# TABELA REGRESSIVA DE IMPOSTO DE RENDA
# ==========================================

def exibir_tabela_ir():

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

    if modalidade == "Poupança":

        st.metric(
            "Imposto de Renda",
            "Isento"
        )

        st.metric(
            "IOF",
            "0,00%"
        )

        st.caption(
            "Simulação de depósitos de pessoa física."
        )

        configuracao["isento_ir"] = True
        configuracao["isento_iof"] = True

        return configuracao

    # LCI e LCA

    if modalidade in ["LCI", "LCA"]:

        st.info(
            "A Lei nº 15.588/2026 estabelece IR de "
            "5% para os títulos abrangidos pelo novo "
            "regime a partir de 01/01/2027."
        )

        st.caption(
            "Títulos emitidos e integralizados até "
            "31/12/2026 preservam o regime anterior."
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

        configuracao["isento_iof"] = True

        st.metric(
            "IR da aplicação inicial",
            formatar_percentual(
                regime["aliquota_fixa"]
            )
        )

        st.caption(regime["descricao"])

        st.caption(
            "Base legal: " + regime["base_legal"]
        )

        st.markdown(
            f"[Consultar legislação oficial]"
            f"({LEI_TRIBUTACAO_2027})"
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
                "novas emissões e possuem tributação "
                "individual no cenário simulado."
            )

        st.caption(
            "IOF considerado zero nesta simulação. "
            "Não são modeladas operações excepcionais "
            "de resgate antecipado."
        )

        st.caption(
            "Não são verificados os prazos mínimos "
            "de vencimento, carência ou liquidez."
        )

    # CDB e Tesouro Direto

    elif (
        modalidade.startswith("CDB")
        or modalidade in MODALIDADES_TESOURO
    ):

        st.metric(
            "Regime de Imposto de Renda",
            "Regressivo"
        )

        st.caption(
            "O IR é calculado individualmente conforme "
            "o prazo de cada aplicação."
        )

        exibir_tabela_ir()

        st.caption(
            "IOF regressivo sobre os rendimentos "
            "nos primeiros 30 dias, quando aplicável."
        )

        st.markdown(
            f"[Decreto nº 6.306/2007]({DECRETO_IOF})"
        )

    # Investimento personalizado

    else:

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
# CUSTOS DO TESOURO DIRETO
# ==========================================

def configurar_custos_tesouro(modalidade):

    st.subheader("Custos e taxas")

    st.metric(
        "Custódia B3 — taxa de referência",
        formatar_percentual(TAXA_CUSTODIA_B3) + " a.a."
    )

    taxa_administrativa = st.number_input(
        "Taxa administrativa anual (%)",
        min_value=0.0,
        max_value=10.0,
        value=0.0,
        step=0.05,
        format="%.2f",
        key=f"administracao_{modalidade}"
    )

    st.caption(
        "Informe a taxa cobrada pela sua instituição "
        "financeira, caso exista."
    )

    saldo_selic_externo = 0.0

    if modalidade == "Tesouro Selic":

        saldo_selic_externo = st.number_input(
            "Saldo de Tesouro Selic em outras instituições (R$)",
            min_value=0.0,
            value=0.0,
            step=500.0,
            key="saldo_selic_externo"
        )

        limite_disponivel = max(
            0.0,
            LIMITE_ISENCAO_SELIC
            - saldo_selic_externo
        )

        st.metric(
            "Limite de isenção disponível",
            formatar_moeda(limite_disponivel)
        )

        st.caption(
            "O modelo considera a isenção de custódia "
            "sobre os primeiros R$ 10 mil em Tesouro Selic "
            "por CPF, mantendo constante o saldo externo."
        )

    st.caption(
        "Custos estimados proporcionalmente aos dias "
        "corridos, com base no patrimônio médio mensal."
    )

    st.markdown(
        f"[Consultar regras do Tesouro Direto]({SITE_TESOURO})"
    )

    return {
        "taxa_custodia": TAXA_CUSTODIA_B3,
        "taxa_administrativa": taxa_administrativa,
        "saldo_selic_externo": saldo_selic_externo
    }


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
        f"Regimes tributários simulados: {descricao}"
    )

    if len(regimes) > 1:

        st.info(
            "A simulação contém aplicações com regimes "
            "tributários diferentes. Consulte o "
            "detalhamento por aporte."
        )


# ==========================================
# MÉTRICAS FINANCEIRAS
# ==========================================

def exibir_metricas(resultado, modalidade):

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

    if modalidade in MODALIDADES_TESOURO:

        col5, col6 = st.columns(2)

        col5.metric(
            "Custódia B3 estimada",
            formatar_moeda(
                resultado["total_custodia"]
            )
        )

        col6.metric(
            "Taxa administrativa",
            formatar_moeda(
                resultado["total_administracao"]
            )
        )

        st.metric(
            "Total de impostos e custos",
            formatar_moeda(
                resultado["total_descontos"]
            )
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
# COMPOSIÇÃO DOS RENDIMENTOS
# ==========================================

def exibir_composicao_rendimentos(resultado):

    rendimento = resultado["rendimento_liquido"]

    if (
        resultado["rendimento_bruto"] <= 0
        or rendimento < 0
    ):

        return

    componentes = {
        "Rendimento líquido": rendimento,
        "Imposto de Renda": resultado["total_ir"],
        "IOF": resultado["total_iof"],
        "Custódia B3": resultado.get(
            "total_custodia",
            0
        ),
        "Taxa administrativa": resultado.get(
            "total_administracao",
            0
        )
    }

    df = pd.DataFrame([
        {
            "Componente": nome,
            "Valor": valor
        }
        for nome, valor in componentes.items()
        if valor > 0
    ])

    if df.empty:
        return

    st.subheader("Composição dos rendimentos")

    fig = px.pie(
        df,
        names="Componente",
        values="Valor",
        hole=0.72,
        color="Componente",
        color_discrete_map={
            "Rendimento líquido": "#C5F36B",
            "Imposto de Renda": "#60A5FA",
            "IOF": "#F87171",
            "Custódia B3": "#EAB308",
            "Taxa administrativa": "#A78BFA"
        }
    )

    fig.update_traces(
        textinfo="percent",
        hovertemplate=(
            "%{label}<br>"
            "R$ %{value:,.2f}<br>"
            "%{percent}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        paper_bgcolor="#101713",
        plot_bgcolor="#101713",
        font_color="#A5B5A9",
        height=320,
        separators=",.",
        margin=dict(
            l=10,
            r=10,
            t=10,
            b=10
        ),
        legend=dict(
            orientation="h",
            y=-0.1,
            x=0
        ),
        annotations=[
            dict(
                text="Rendimentos",
                x=0.5,
                y=0.5,
                font=dict(
                    size=14,
                    color="#A5B5A9"
                ),
                showarrow=False
            )
        ]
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

        colunas_custos = [
            "Custódia B3",
            "Taxa administrativa",
            "Total de custos"
        ]

        for coluna in colunas_custos:

            if coluna in df.columns:

                colunas.append(coluna)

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

    titulo_detalhamento = (
        "Aniversários e rendimentos por depósito"
        if resultado.get("modalidade") == "Poupança"
        else "Tributação por aporte"
    )

    with st.expander(titulo_detalhamento):

        df = pd.DataFrame(
            resultado["detalhamento_aportes"]
        )

        if df.empty:

            st.info("Nenhuma aplicação realizada.")

            return

        for coluna in [
            "Data da aplicação",
            "Data do resgate",
            "Data-base de aniversário"
        ]:

            if coluna not in df.columns:
                continue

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

        if resultado.get("modalidade") in MODALIDADES_TESOURO:

            df = df.rename(columns={
                "Rendimento líquido": (
                    "Rendimento após impostos, antes dos custos"
                )
            })

        st.dataframe(
            df,
            hide_index=True,
            width="stretch"
        )

        if resultado.get("modalidade") == "Poupança":

            st.caption(
                "Cada depósito possui sua própria "
                "data-base de aniversário. Depósitos "
                "nos dias 29, 30 e 31 utilizam o "
                "primeiro dia do mês seguinte."
            )

        else:

            st.caption(
                "Estimativa da tributação individual "
                "no resgate final de cada aplicação."
            )

        if resultado.get("modalidade") in MODALIDADES_TESOURO:

            st.caption(
                "Os custos de custódia e administração "
                "são consolidados no patrimônio total "
                "e não distribuídos individualmente "
                "entre os aportes."
            )

    if resultado.get("modalidade") in MODALIDADES_TESOURO:

        with st.expander("Detalhamento dos custos"):

            tabela = pd.DataFrame({
                "Descrição": [
                    "Custódia B3",
                    "Taxa administrativa",
                    "Total de custos",
                    "Impostos",
                    "Total de descontos"
                ],
                "Valor": [
                    resultado["total_custodia"],
                    resultado["total_administracao"],
                    resultado["total_custos"],
                    resultado["total_impostos"],
                    resultado["total_descontos"]
                ]
            })

            tabela["Valor"] = tabela["Valor"].apply(
                formatar_moeda
            )

            st.dataframe(
                tabela,
                hide_index=True,
                width="stretch"
            )

            st.caption(
                resultado["metodologia_custos"]
            )


# ==========================================
# BASES LEGAIS E LIMITAÇÕES
# ==========================================

def exibir_bases_legais(modalidade):

    with st.expander("Legislação e premissas tributárias"):

        if modalidade == "Poupança":

            st.markdown("""
            **Remuneração da poupança**

            [Lei nº 8.177/1991](https://www.planalto.gov.br/ccivil_03/leis/l8177.htm)

            [Lei nº 12.703/2012](https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2012/lei/l12703.htm)

            - Depósitos realizados a partir de 04/05/2012.
            - Selic e TR constantes na projeção.
            - Rendimentos por aniversário completo.
            - Simulação para pessoas físicas.
            - Sem retiradas intermediárias.
            """)

            st.caption(
                "Modelo educacional simplificado. "
                "Referências sujeitas à revisão."
            )

            return

        st.markdown(
            f"""
            **Imposto de Renda regressivo**

            [Lei nº 11.033/2004]({LEI_IR})

            **IOF sobre aplicações financeiras**

            [Decreto nº 6.306/2007]({DECRETO_IOF})
            """
        )

        if modalidade in ["LCI", "LCA"]:

            st.markdown(
                f"""
                **Tributação de LCI e LCA**

                [Lei nº 15.588/2026]({LEI_TRIBUTACAO_2027})

                - Art. 36: alíquota de 5% de IR.
                - Art. 38: preservação do regime anterior.
                - Art. 40, IV: efeitos a partir de 01/01/2027.
                - Aportes futuros considerados novas emissões.
                """
            )

            st.caption(
                "Modelo simplificado para pessoas físicas. "
                "Não contempla todas as situações especiais "
                "ou normas complementares."
            )

        if modalidade in MODALIDADES_TESOURO:

            st.markdown(
                f"""
                **Tesouro Direto**

                [Portal oficial do Tesouro Direto]({SITE_TESOURO})

                - Rentabilidade projetada com taxas constantes.
                - Custódia estimada sobre o patrimônio médio.
                - Taxa administrativa configurável.
                - Sem pagamento de juros semestrais.
                - Sem marcação a mercado.
                """
            )

        st.warning(
            "O FinanceLab possui finalidade educacional. "
            "As regras tributárias e financeiras são "
            "representadas por modelos simplificados."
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

    eh_tesouro = (
        modalidade in MODALIDADES_TESOURO
    )

    st.info(produto["descricao"])

    if eh_tesouro:

        st.caption(
            "Projeção de títulos sem juros semestrais. "
            "O resgate antecipado pode apresentar "
            "resultados diferentes devido à marcação "
            "a mercado."
        )

    esquerda, direita = st.columns([1, 2])

    configuracao_custos = {}

    configuracao_poupanca = {}

    eh_poupanca = modalidade == "Poupança" 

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

            try:

                if eh_poupanca:

                    configuracao_poupanca = (
                        configurar_rentabilidade_poupanca()
                    )

                else:

                    taxa_anual = configurar_rentabilidade(
                        modalidade
                    )

            except ValueError as erro:

                st.error(str(erro))

                return

            st.divider()

            configuracao_tributaria = (
                configurar_tributacao(
                    modalidade=modalidade,
                    data_inicial=data_inicial,
                    meses=meses,
                    aporte=aporte
                )
            )

            if eh_tesouro:

                st.divider()

                configuracao_custos = (
                    configurar_custos_tesouro(
                        modalidade
                    )
                )

    if configuracao_tributaria is None:
        return

    # ======================================
    # EXECUÇÃO DA SIMULAÇÃO
    # ======================================

    try:

        if eh_poupanca:

            resultado = simular_poupanca(
                capital=capital,
                aporte=aporte,
                meses=meses,
                data_inicial=data_inicial,
                **configuracao_poupanca
            )

        elif eh_tesouro:

            resultado = simular_tesouro_direto(
                modalidade=modalidade,
                capital=capital,
                aporte=aporte,
                taxa_anual=taxa_anual,
                meses=meses,
                data_inicial=data_inicial,
                **configuracao_custos
            )

        else:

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

        exibir_metricas(
            resultado,
            modalidade
        )

        exibir_resumo_tributario(resultado)

        st.subheader("Evolução patrimonial")

        exibir_grafico(resultado)

        exibir_composicao_rendimentos(
            resultado
        )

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

    exibir_bases_legais(modalidade)

    if eh_poupanca:

        st.caption(
            "A poupança remunera os depósitos por "
            "aniversários completos. A taxa anual "
            "equivalente não garante o mesmo retorno "
            "em períodos sem aniversário completo."
        )

    st.caption(
        "Simulação educacional para pessoas físicas, "
        "com taxas constantes, aportes ao final de "
        "cada mês e capitalização mensal equivalente. "
        "Não considera carência, liquidez, vencimentos "
        "individuais, preços reais dos títulos, "
        "tributação mínima anual de altas rendas "
        "ou oscilações futuras dos indicadores."
    )

    if eh_tesouro:

        st.caption(
            "Os custos são estimados mensalmente. "
            "Não são reproduzidos os eventos reais "
            "de cobrança, a marcação a mercado "
            "ou os fluxos de juros semestrais."
        )
