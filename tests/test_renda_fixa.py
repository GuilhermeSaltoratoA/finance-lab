
from datetime import date

import pytest

from src.renda_fixa import (
    validar_taxa,
    validar_parametros,
    taxa_anual_para_mensal,
    taxa_mensal_para_anual,
    calcular_prefixado,
    calcular_pos_fixado,
    calcular_hibrido,
    adicionar_meses,
    simular_renda_fixa
)


# ==========================================
# CONVERSÃO DE TAXAS
# ==========================================

def test_taxa_anual_para_mensal():

    resultado = taxa_anual_para_mensal(12)

    assert resultado == pytest.approx(
        0.9488792934583
    )


def test_taxa_mensal_para_anual():

    resultado = taxa_mensal_para_anual(1)

    assert resultado == pytest.approx(
        12.6825030132
    )


@pytest.mark.parametrize(
    "taxa",
    [-5, 0, 4.5, 12, 13.65, 20, 100]
)
def test_equivalencia_de_taxas(taxa):

    mensal = taxa_anual_para_mensal(taxa)
    anual = taxa_mensal_para_anual(mensal)

    assert anual == pytest.approx(
        taxa,
        abs=1e-10
    )


# ==========================================
# RENTABILIDADE PREFIXADA
# ==========================================

@pytest.mark.parametrize(
    "taxa",
    [0, 5, 10, 12, 15, 20]
)
def test_prefixado(taxa):

    assert calcular_prefixado(taxa) == taxa


# ==========================================
# RENTABILIDADE PÓS-FIXADA
# ==========================================

def test_cdb_100_porcento_cdi():

    resultado = calcular_pos_fixado(
        cdi_anual=13.65,
        percentual_cdi=100
    )

    assert resultado == pytest.approx(13.65)


def test_cdb_110_porcento_cdi():

    resultado = calcular_pos_fixado(
        cdi_anual=12,
        percentual_cdi=110
    )

    esperado = (
        1 + ((1.12 ** (1 / 252)) - 1) * 1.10
    ) ** 252 - 1

    assert resultado == pytest.approx(
        esperado * 100
    )

    assert resultado > 12


def test_cdb_90_porcento_cdi():

    resultado = calcular_pos_fixado(
        cdi_anual=12,
        percentual_cdi=90
    )

    assert 0 < resultado < 12


def test_percentual_cdi_zero():

    resultado = calcular_pos_fixado(
        cdi_anual=13.65,
        percentual_cdi=0
    )

    assert resultado == pytest.approx(0)


def test_cdi_zero():

    resultado = calcular_pos_fixado(
        cdi_anual=0,
        percentual_cdi=110
    )

    assert resultado == pytest.approx(0)


@pytest.mark.parametrize(
    "percentual",
    [
        -1,
        -100,
        float("nan"),
        float("inf")
    ]
)
def test_percentual_cdi_invalido(percentual):

    with pytest.raises(ValueError):
        calcular_pos_fixado(
            cdi_anual=12,
            percentual_cdi=percentual
        )


# ==========================================
# RENTABILIDADE HÍBRIDA
# ==========================================

def test_ipca_mais_taxa_real():

    resultado = calcular_hibrido(
        ipca_anual=4.5,
        taxa_real=6
    )

    assert resultado == pytest.approx(10.77)


def test_ipca_negativo():

    resultado = calcular_hibrido(
        ipca_anual=-2,
        taxa_real=6
    )

    assert resultado == pytest.approx(3.88)


def test_ipca_zero():

    resultado = calcular_hibrido(
        ipca_anual=0,
        taxa_real=6
    )

    assert resultado == pytest.approx(6)


# ==========================================
# MANIPULAÇÃO DE DATAS
# ==========================================

def test_adicionar_meses():

    resultado = adicionar_meses(
        date(2026, 1, 15),
        12
    )

    assert resultado == date(2027, 1, 15)


def test_fevereiro_ano_normal():

    resultado = adicionar_meses(
        date(2026, 1, 31),
        1
    )

    assert resultado == date(2026, 2, 28)


def test_fevereiro_ano_bissexto():

    resultado = adicionar_meses(
        date(2028, 1, 31),
        1
    )

    assert resultado == date(2028, 2, 29)


def test_mudanca_de_ano():

    resultado = adicionar_meses(
        date(2026, 12, 15),
        1
    )

    assert resultado == date(2027, 1, 15)


# ==========================================
# SIMULAÇÃO DE RENDA FIXA
# ==========================================

def test_simulacao_cdb_prefixado():

    resultado = simular_renda_fixa(
        capital=10000,
        aporte=0,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2026, 1, 1)
    )

    assert resultado["total_investido"] == 10000

    assert resultado["patrimonio_bruto"] == pytest.approx(
        11200
    )

    assert resultado["rendimento_bruto"] == pytest.approx(
        1200
    )

    assert resultado["total_ir"] == pytest.approx(210)

    assert resultado["total_iof"] == 0

    assert resultado["patrimonio_liquido"] == pytest.approx(
        10990
    )

    assert resultado["rendimento_liquido"] == pytest.approx(
        990
    )


def test_simulacao_com_isencao():

    resultado = simular_renda_fixa(
        capital=10000,
        aporte=0,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2026, 1, 1),
        isento_ir=True,
        isento_iof=True
    )

    assert resultado["total_impostos"] == 0

    assert resultado["patrimonio_liquido"] == pytest.approx(
        11200
    )


def test_simulacao_com_aportes():

    resultado = simular_renda_fixa(
        capital=1000,
        aporte=200,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2026, 1, 1)
    )

    taxa_mensal = 1.12 ** (1 / 12) - 1

    esperado = (
        1000 * 1.12
        + 200 * (
            (1 + taxa_mensal) ** 12 - 1
        ) / taxa_mensal
    )

    assert resultado["total_investido"] == 3400

    assert resultado["patrimonio_bruto"] == pytest.approx(
        esperado
    )

    assert len(
        resultado["detalhamento_aportes"]
    ) == 13


def test_simulacao_taxa_zero():

    resultado = simular_renda_fixa(
        capital=1000,
        aporte=100,
        taxa_anual=0,
        meses=12
    )

    assert resultado["total_investido"] == 2200
    assert resultado["patrimonio_bruto"] == 2200
    assert resultado["patrimonio_liquido"] == 2200
    assert resultado["total_impostos"] == 0


def test_simulacao_capital_zero():

    resultado = simular_renda_fixa(
        capital=0,
        aporte=0,
        taxa_anual=12,
        meses=12
    )

    assert resultado["patrimonio_bruto"] == 0
    assert resultado["patrimonio_liquido"] == 0
    assert resultado["total_impostos"] == 0


def test_simulacao_taxa_negativa():

    resultado = simular_renda_fixa(
        capital=1000,
        aporte=0,
        taxa_anual=-5,
        meses=12
    )

    assert resultado["patrimonio_bruto"] == pytest.approx(
        950
    )

    assert resultado["total_impostos"] == 0


def test_tributacao_individual_dos_aportes():

    resultado = simular_renda_fixa(
        capital=10000,
        aporte=1000,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2026, 1, 1)
    )

    aportes = resultado["detalhamento_aportes"]

    assert len(aportes) == 13

    assert aportes[0]["Alíquota IR (%)"] == 17.5

    assert aportes[-2]["Alíquota IR (%)"] == 22.5

    assert aportes[-1]["Rendimento bruto"] == 0

    assert aportes[-1]["IR"] == 0

    assert resultado["total_ir"] == pytest.approx(
        sum(aporte["IR"] for aporte in aportes)
    )

    assert resultado["total_iof"] == pytest.approx(
        sum(aporte["IOF"] for aporte in aportes)
    )


def test_consistencia_dos_resultados():

    resultado = simular_renda_fixa(
        capital=10000,
        aporte=500,
        taxa_anual=13.65,
        meses=24,
        data_inicial=date(2026, 1, 1)
    )

    assert resultado["patrimonio_liquido"] == pytest.approx(
        resultado["patrimonio_bruto"]
        - resultado["total_impostos"]
    )

    assert resultado["rendimento_liquido"] == pytest.approx(
        resultado["patrimonio_liquido"]
        - resultado["total_investido"]
    )

    assert resultado["total_impostos"] == pytest.approx(
        resultado["total_ir"]
        + resultado["total_iof"]
    )

    assert len(resultado["historico"]) == 25


# ==========================================
# VALIDAÇÃO DE ENTRADAS
# ==========================================

@pytest.mark.parametrize(
    "taxa",
    [
        -100,
        -101,
        float("nan"),
        float("inf"),
        float("-inf")
    ]
)
def test_taxa_invalida(taxa):

    with pytest.raises(ValueError):
        validar_taxa(taxa)


@pytest.mark.parametrize(
    "capital, aporte, meses",
    [
        (-1000, 0, 12),
        (1000, -100, 12),
        (1000, 0, 0),
        (1000, 0, -1),
        (1000, 0, 1.5),
        (float("nan"), 0, 12),
        (1000, float("inf"), 12)
    ]
)
def test_parametros_invalidos(
    capital,
    aporte,
    meses
):

    with pytest.raises(ValueError):
        validar_parametros(
            capital,
            aporte,
            meses
        )


def test_data_inicial_invalida():

    with pytest.raises(ValueError):

        simular_renda_fixa(
            capital=1000,
            aporte=0,
            taxa_anual=12,
            meses=12,
            data_inicial="01/01/2026"
        )
