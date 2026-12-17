
import math

from src.renda_fixa import (
    calcular_prefixado,
    calcular_hibrido,
    simular_renda_fixa
)


# ==========================================
# CONFIGURAÇÕES DO TESOURO DIRETO
# ==========================================

TAXA_CUSTODIA_B3 = 0.20

LIMITE_ISENCAO_SELIC = 10000.0

MODALIDADES_TESOURO = (
    "Tesouro Selic",
    "Tesouro Prefixado",
    "Tesouro IPCA+"
)


# ==========================================
# VALIDAÇÕES
# ==========================================

def validar_modalidade(modalidade):

    if modalidade not in MODALIDADES_TESOURO:

        raise ValueError(
            "Modalidade do Tesouro Direto inválida."
        )


def validar_valor(valor, nome):

    if not math.isfinite(valor) or valor < 0:

        raise ValueError(
            f"{nome} inválido."
        )


def validar_taxa_custo(taxa):

    if not math.isfinite(taxa) or not 0 <= taxa <= 100:

        raise ValueError(
            "Taxa de custo inválida."
        )


# ==========================================
# RENTABILIDADE DO TESOURO SELIC
# ==========================================

def calcular_tesouro_selic(
    selic_anual,
    taxa_adicional=0.0
):

    return calcular_hibrido(
        selic_anual,
        taxa_adicional
    )


# ==========================================
# RENTABILIDADE DO TESOURO PREFIXADO
# ==========================================

def calcular_tesouro_prefixado(taxa_anual):

    return calcular_prefixado(
        taxa_anual
    )


# ==========================================
# RENTABILIDADE DO TESOURO IPCA+
# ==========================================

def calcular_tesouro_ipca(
    ipca_anual,
    taxa_real
):

    return calcular_hibrido(
        ipca_anual,
        taxa_real
    )


# ==========================================
# BASE DE CÁLCULO DA CUSTÓDIA B3
# ==========================================

def calcular_base_custodia(
    modalidade,
    patrimonio,
    saldo_selic_externo=0.0
):

    validar_modalidade(modalidade)

    validar_valor(
        patrimonio,
        "Patrimônio"
    )

    validar_valor(
        saldo_selic_externo,
        "Saldo externo do Tesouro Selic"
    )

    if modalidade == "Tesouro Selic":

        limite_disponivel = max(
            0.0,
            LIMITE_ISENCAO_SELIC
            - saldo_selic_externo
        )

        return max(
            0.0,
            patrimonio - limite_disponivel
        )

    return patrimonio


# ==========================================
# ESTIMATIVA DA TAXA DE CUSTÓDIA
# ==========================================

def calcular_custodia(
    modalidade,
    patrimonio,
    dias=365,
    taxa_custodia=TAXA_CUSTODIA_B3,
    saldo_selic_externo=0.0
):

    validar_taxa_custo(taxa_custodia)

    if not isinstance(dias, int) or dias < 0:

        raise ValueError(
            "Quantidade de dias inválida."
        )

    base_custodia = calcular_base_custodia(
        modalidade=modalidade,
        patrimonio=patrimonio,
        saldo_selic_externo=saldo_selic_externo
    )

    return (
        base_custodia
        * taxa_custodia
        / 100
        * dias
        / 365
    )


# ==========================================
# TAXA ADMINISTRATIVA
# ==========================================

def calcular_taxa_administrativa(
    patrimonio,
    taxa_administrativa=0.0,
    dias=365
):

    validar_valor(
        patrimonio,
        "Patrimônio"
    )

    validar_taxa_custo(
        taxa_administrativa
    )

    if not isinstance(dias, int) or dias < 0:

        raise ValueError(
            "Quantidade de dias inválida."
        )

    return (
        patrimonio
        * taxa_administrativa
        / 100
        * dias
        / 365
    )


# ==========================================
# SIMULAÇÃO DO TESOURO DIRETO
# ==========================================

def simular_tesouro_direto(
    modalidade,
    capital,
    aporte,
    taxa_anual,
    meses,
    data_inicial=None,
    taxa_custodia=TAXA_CUSTODIA_B3,
    taxa_administrativa=0.0,
    saldo_selic_externo=0.0
):

    validar_modalidade(modalidade)

    validar_taxa_custo(taxa_custodia)

    validar_taxa_custo(
        taxa_administrativa
    )

    validar_valor(
        saldo_selic_externo,
        "Saldo externo do Tesouro Selic"
    )

    # Reutiliza o motor financeiro existente.

    resultado = simular_renda_fixa(
        capital=capital,
        aporte=aporte,
        taxa_anual=taxa_anual,
        meses=meses,
        data_inicial=data_inicial,
        modalidade=modalidade,
        isento_ir=False,
        isento_iof=False
    )

    historico = resultado["historico"]

    total_custodia = 0.0
    total_administracao = 0.0

    historico[0]["Custódia B3"] = 0.0
    historico[0]["Taxa administrativa"] = 0.0
    historico[0]["Total de custos"] = 0.0

    # ======================================
    # ESTIMATIVA DOS CUSTOS POR PERÍODO
    # ======================================

    for indice in range(1, len(historico)):

        anterior = historico[indice - 1]
        atual = historico[indice]

        dias = (
            atual["Data"] - anterior["Data"]
        ).days

        patrimonio_inicial = anterior[
            "Patrimônio bruto"
        ]

        aporte_periodo = (
            atual["Total investido"]
            - anterior["Total investido"]
        )

        patrimonio_final = (
            atual["Patrimônio bruto"]
            - aporte_periodo
        )

        # O aporte realizado no final do mês
        # não participa dos custos do período.

        base_inicial = calcular_base_custodia(
            modalidade,
            patrimonio_inicial,
            saldo_selic_externo
        )

        base_final = calcular_base_custodia(
            modalidade,
            patrimonio_final,
            saldo_selic_externo
        )

        base_media_custodia = (
            base_inicial + base_final
        ) / 2

        patrimonio_medio = (
            patrimonio_inicial
            + patrimonio_final
        ) / 2

        custodia_periodo = (
            base_media_custodia
            * taxa_custodia
            / 100
            * dias
            / 365
        )

        administracao_periodo = (
            calcular_taxa_administrativa(
                patrimonio=patrimonio_medio,
                taxa_administrativa=taxa_administrativa,
                dias=dias
            )
        )

        total_custodia += custodia_periodo

        total_administracao += administracao_periodo

        total_custos = (
            total_custodia
            + total_administracao
        )

        atual["Custódia B3"] = total_custodia

        atual["Taxa administrativa"] = (
            total_administracao
        )

        atual["Total de custos"] = total_custos

        atual["Patrimônio líquido"] -= total_custos

        atual["Rendimento líquido"] -= total_custos

    # ======================================
    # CONSOLIDAÇÃO DOS RESULTADOS
    # ======================================

    total_custos = (
        total_custodia
        + total_administracao
    )

    resultado["patrimonio_liquido"] = historico[-1][
        "Patrimônio líquido"
    ]

    resultado["rendimento_liquido"] = historico[-1][
        "Rendimento líquido"
    ]

    resultado["total_custodia"] = total_custodia

    resultado["total_administracao"] = (
        total_administracao
    )

    resultado["total_custos"] = total_custos

    resultado["total_descontos"] = (
        resultado["total_impostos"]
        + total_custos
    )

    resultado["taxa_custodia"] = taxa_custodia

    resultado["taxa_administrativa"] = (
        taxa_administrativa
    )

    resultado["saldo_selic_externo"] = (
        saldo_selic_externo
    )

    resultado["metodologia_custos"] = (
        "Estimativa proporcional aos dias corridos, "
        "com base no patrimônio médio mensal."
    )

    resultado["marcacao_a_mercado"] = False

    return resultado
