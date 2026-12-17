
from datetime import date, datetime

import pytest

from src.poupanca import (
    LIMITE_SELIC,
    PERCENTUAL_SELIC,
    TAXA_MENSAL_FIXA,
    DATA_NOVA_POUPANCA,
    identificar_regra_poupanca,
    calcular_rentabilidade_poupanca,
    calcular_rentabilidade_anual_poupanca,
    obter_data_base_aniversario,
    calcular_aniversarios,
    calcular_rendimento_deposito,
    simular_poupanca
)


# ==========================================
# CONFIGURAÇÕES
# ==========================================

def test_configuracoes_poupanca():

    assert LIMITE_SELIC == 8.5
    assert PERCENTUAL_SELIC == 70
    assert TAXA_MENSAL_FIXA == 0.5
    assert DATA_NOVA_POUPANCA == date(2012, 5, 4)


# ==========================================
# REGRA DE REMUNERAÇÃO
# ==========================================

@pytest.mark.parametrize(
    "selic",
    [8.51, 9, 10, 12, 13.75, 15, 20]
)
def test_selic_acima_limite(selic):

    resultado = identificar_regra_poupanca(selic)

    assert resultado["regime"] == "taxa_fixa"
    assert resultado["taxa_basica_mensal"] == 0.5


@pytest.mark.parametrize(
    "selic",
    [0, 2, 4, 6, 8, 8.49, 8.5]
)
def test_selic_igual_ou_abaixo_limite(selic):

    resultado = identificar_regra_poupanca(selic)

    esperado = (
        (1 + selic * 0.7 / 100) ** (1 / 12)
        - 1
    ) * 100

    assert resultado["regime"] == "percentual_selic"

    assert resultado["taxa_basica_mensal"] == pytest.approx(
        esperado
    )


def test_limite_exato_selic():

    resultado = identificar_regra_poupanca(8.5)

    assert resultado["regime"] == "percentual_selic"

    assert resultado["taxa_basica_mensal"] == pytest.approx(
        0.4828042512537767
    )


# ==========================================
# RENTABILIDADE MENSAL
# ==========================================

def test_rentabilidade_mensal_com_tr():

    resultado = calcular_rentabilidade_poupanca(
        selic_anual=13.75,
        tr_mensal=0.169
    )

    assert resultado == pytest.approx(0.669845)


def test_rentabilidade_mensal_tr_zero():

    resultado = calcular_rentabilidade_poupanca(
        selic_anual=13.75,
        tr_mensal=0
    )

    assert resultado == pytest.approx(0.5)


def test_rentabilidade_selic_zero():

    resultado = calcular_rentabilidade_poupanca(
        selic_anual=0,
        tr_mensal=0.169
    )

    assert resultado == pytest.approx(0.169)


def test_rentabilidade_total_zero():

    resultado = calcular_rentabilidade_poupanca(
        selic_anual=0,
        tr_mensal=0
    )

    assert resultado == 0


def test_rentabilidade_selic_baixa():

    resultado = calcular_rentabilidade_poupanca(
        selic_anual=6,
        tr_mensal=0.1
    )

    esperado = (
        1.042 ** (1 / 12) * 1.001 - 1
    ) * 100

    assert resultado == pytest.approx(esperado)


# ==========================================
# RENTABILIDADE ANUAL
# ==========================================

def test_rentabilidade_anual():

    resultado = calcular_rentabilidade_anual_poupanca(
        selic_anual=13.75,
        tr_mensal=0.169
    )

    esperado = (
        (1.005 * 1.00169) ** 12 - 1
    ) * 100

    assert resultado == pytest.approx(esperado)


def test_rentabilidade_anual_sem_tr():

    resultado = calcular_rentabilidade_anual_poupanca(
        selic_anual=13.75,
        tr_mensal=0
    )

    assert resultado == pytest.approx(
        6.16778118645
    )


def test_rentabilidade_anual_selic_baixa():

    resultado = calcular_rentabilidade_anual_poupanca(
        selic_anual=6,
        tr_mensal=0
    )

    assert resultado == pytest.approx(4.2)


# ==========================================
# DATA-BASE DE ANIVERSÁRIO
# ==========================================

@pytest.mark.parametrize(
    "dia",
    [1, 5, 10, 15, 20, 28]
)
def test_data_base_normal(dia):

    deposito = date(2026, 12, dia)

    assert obter_data_base_aniversario(
        deposito
    ) == deposito


@pytest.mark.parametrize(
    "dia",
    [29, 30, 31]
)
def test_data_base_final_mes(dia):

    resultado = obter_data_base_aniversario(
        date(2026, 12, dia)
    )

    assert resultado == date(2027, 1, 1)


def test_data_base_fevereiro_bissexto():

    resultado = obter_data_base_aniversario(
        date(2028, 2, 29)
    )

    assert resultado == date(2028, 3, 1)


def test_data_base_fevereiro_normal():

    resultado = obter_data_base_aniversario(
        date(2027, 2, 28)
    )

    assert resultado == date(2027, 2, 28)


# ==========================================
# ANIVERSÁRIOS COMPLETOS
# ==========================================

@pytest.mark.parametrize(
    "resgate, esperado",
    [
        (date(2026, 12, 17), 0),
        (date(2027, 1, 1), 0),
        (date(2027, 1, 16), 0),
        (date(2027, 1, 17), 1),
        (date(2027, 1, 18), 1),
        (date(2027, 2, 16), 1),
        (date(2027, 2, 17), 2),
        (date(2027, 12, 17), 12),
        (date(2028, 12, 17), 24)
    ]
)
def test_aniversarios_completos(
    resgate,
    esperado
):

    resultado = calcular_aniversarios(
        date(2026, 12, 17),
        resgate
    )

    assert resultado == esperado


@pytest.mark.parametrize(
    "resgate, esperado",
    [
        (date(2026, 12, 31), 0),
        (date(2027, 1, 1), 0),
        (date(2027, 1, 31), 0),
        (date(2027, 2, 1), 1),
        (date(2027, 3, 1), 2)
    ]
)
def test_aniversarios_deposito_dia_31(
    resgate,
    esperado
):

    resultado = calcular_aniversarios(
        date(2026, 12, 31),
        resgate
    )

    assert resultado == esperado


# ==========================================
# RENDIMENTO INDIVIDUAL
# ==========================================

def test_deposito_antes_aniversario():

    resultado = calcular_rendimento_deposito(
        valor=1000,
        taxa_mensal=0.5,
        data_deposito=date(2026, 12, 17),
        data_resgate=date(2027, 1, 16)
    )

    assert resultado["aniversarios"] == 0
    assert resultado["patrimonio"] == 1000
    assert resultado["rendimento"] == 0


def test_deposito_no_aniversario():

    resultado = calcular_rendimento_deposito(
        valor=1000,
        taxa_mensal=0.5,
        data_deposito=date(2026, 12, 17),
        data_resgate=date(2027, 1, 17)
    )

    assert resultado["aniversarios"] == 1
    assert resultado["patrimonio"] == pytest.approx(1005)
    assert resultado["rendimento"] == pytest.approx(5)


def test_deposito_doze_aniversarios():

    resultado = calcular_rendimento_deposito(
        valor=10000,
        taxa_mensal=0.5,
        data_deposito=date(2026, 12, 17),
        data_resgate=date(2027, 12, 17)
    )

    assert resultado["aniversarios"] == 12

    assert resultado["patrimonio"] == pytest.approx(
        10000 * 1.005 ** 12
    )


# ==========================================
# SIMULAÇÃO SEM APORTES
# ==========================================

def test_simulacao_poupanca():

    resultado = simular_poupanca(
        capital=10000,
        aporte=0,
        selic_anual=13.75,
        tr_mensal=0.169,
        meses=12,
        data_inicial=date(2026, 12, 17)
    )

    esperado = (
        10000 * (1.005 * 1.00169) ** 12
    )

    assert resultado["total_investido"] == 10000

    assert resultado["patrimonio_bruto"] == pytest.approx(
        esperado
    )

    assert resultado["patrimonio_liquido"] == pytest.approx(
        esperado
    )

    assert resultado["rendimento_liquido"] == pytest.approx(
        esperado - 10000
    )

    assert resultado["total_ir"] == 0
    assert resultado["total_iof"] == 0
    assert resultado["total_impostos"] == 0
    assert resultado["total_custos"] == 0

    assert resultado["regimes_tributarios"] == [
        "isento"
    ]


def test_simulacao_selic_baixa():

    resultado = simular_poupanca(
        capital=10000,
        aporte=0,
        selic_anual=6,
        tr_mensal=0,
        meses=12,
        data_inicial=date(2026, 12, 17)
    )

    assert resultado["patrimonio_liquido"] == pytest.approx(
        10420
    )


# ==========================================
# SIMULAÇÃO COM APORTES
# ==========================================

def test_simulacao_com_aportes():

    resultado = simular_poupanca(
        capital=1000,
        aporte=200,
        selic_anual=13.75,
        tr_mensal=0,
        meses=12,
        data_inicial=date(2026, 12, 17)
    )

    esperado = (
        1000 * 1.005 ** 12
        + 200 * (
            (1.005 ** 12 - 1) / 0.005
        )
    )

    assert resultado["total_investido"] == 3400

    assert resultado["patrimonio_liquido"] == pytest.approx(
        esperado
    )

    assert len(resultado["historico"]) == 13

    assert len(
        resultado["detalhamento_aportes"]
    ) == 13


def test_aporte_final_sem_rendimento():

    resultado = simular_poupanca(
        capital=1000,
        aporte=200,
        selic_anual=13.75,
        tr_mensal=0,
        meses=12,
        data_inicial=date(2026, 12, 17)
    )

    ultimo = resultado["detalhamento_aportes"][-1]

    assert ultimo["Aniversários completos"] == 0
    assert ultimo["Rendimento bruto"] == 0
    assert ultimo["Rendimento líquido"] == 0


def test_simulacao_deposito_dia_31():

    resultado = simular_poupanca(
        capital=10000,
        aporte=0,
        selic_anual=13.75,
        tr_mensal=0,
        meses=1,
        data_inicial=date(2026, 12, 31)
    )

    assert resultado["patrimonio_liquido"] == 10000

    assert resultado["rendimento_liquido"] == 0


# ==========================================
# CONSISTÊNCIA FINANCEIRA
# ==========================================

def test_consistencia_resultados():

    resultado = simular_poupanca(
        capital=10000,
        aporte=500,
        selic_anual=13.75,
        tr_mensal=0.169,
        meses=24,
        data_inicial=date(2026, 12, 17)
    )

    assert resultado["patrimonio_bruto"] == pytest.approx(
        resultado["patrimonio_liquido"]
    )

    assert resultado["rendimento_liquido"] == pytest.approx(
        resultado["patrimonio_liquido"]
        - resultado["total_investido"]
    )

    assert resultado["rendimento_liquido"] == pytest.approx(
        sum(
            item["Rendimento líquido"]
            for item in resultado["detalhamento_aportes"]
        )
    )

    assert resultado["total_impostos"] == 0


def test_historico_crescente():

    resultado = simular_poupanca(
        capital=10000,
        aporte=500,
        selic_anual=13.75,
        tr_mensal=0.169,
        meses=12
    )

    historico = resultado["historico"]

    for anterior, atual in zip(
        historico,
        historico[1:]
    ):

        assert (
            atual["Patrimônio líquido"]
            >= anterior["Patrimônio líquido"]
        )


# ==========================================
# CASOS EXTREMOS
# ==========================================

def test_capital_zero():

    resultado = simular_poupanca(
        capital=0,
        aporte=0,
        selic_anual=13.75,
        tr_mensal=0,
        meses=12
    )

    assert resultado["patrimonio_liquido"] == 0
    assert resultado["rendimento_liquido"] == 0
    assert resultado["detalhamento_aportes"] == []
    assert resultado["regimes_tributarios"] == []


def test_taxas_zero():

    resultado = simular_poupanca(
        capital=1000,
        aporte=100,
        selic_anual=0,
        tr_mensal=0,
        meses=12
    )

    assert resultado["total_investido"] == 2200
    assert resultado["patrimonio_liquido"] == 2200
    assert resultado["rendimento_liquido"] == 0


def test_apenas_aportes():

    resultado = simular_poupanca(
        capital=0,
        aporte=100,
        selic_anual=13.75,
        tr_mensal=0,
        meses=12
    )

    assert resultado["total_investido"] == 1200
    assert len(resultado["detalhamento_aportes"]) == 12


# ==========================================
# VALIDAÇÃO DOS INDICADORES
# ==========================================

@pytest.mark.parametrize(
    "selic",
    [-1, float("nan"), float("inf"), float("-inf")]
)
def test_selic_invalida(selic):

    with pytest.raises(ValueError):

        identificar_regra_poupanca(selic)


@pytest.mark.parametrize(
    "tr",
    [-1, float("nan"), float("inf"), float("-inf")]
)
def test_tr_invalida(tr):

    with pytest.raises(ValueError):

        calcular_rentabilidade_poupanca(
            selic_anual=13.75,
            tr_mensal=tr
        )


@pytest.mark.parametrize(
    "valor",
    [-1, float("nan"), float("inf")]
)
def test_valor_deposito_invalido(valor):

    with pytest.raises(ValueError):

        calcular_rendimento_deposito(
            valor=valor,
            taxa_mensal=0.5,
            data_deposito=date(2026, 12, 17),
            data_resgate=date(2027, 1, 17)
        )


def test_taxa_mensal_invalida():

    with pytest.raises(ValueError):

        calcular_rendimento_deposito(
            valor=1000,
            taxa_mensal=-1,
            data_deposito=date(2026, 12, 17),
            data_resgate=date(2027, 1, 17)
        )


# ==========================================
# VALIDAÇÃO DE DATAS
# ==========================================

@pytest.mark.parametrize(
    "data_invalida",
    [None, "17/12/2026", datetime(2026, 12, 17)]
)
def test_data_deposito_invalida(data_invalida):

    with pytest.raises(ValueError):

        obter_data_base_aniversario(data_invalida)


def test_data_resgate_invalida():

    with pytest.raises(ValueError):

        calcular_aniversarios(
            date(2026, 12, 17),
            "17/01/2027"
        )


def test_resgate_anterior_deposito():

    with pytest.raises(ValueError):

        calcular_aniversarios(
            date(2026, 12, 17),
            date(2026, 12, 16)
        )


def test_data_inicial_invalida():

    with pytest.raises(ValueError):

        simular_poupanca(
            capital=1000,
            aporte=0,
            selic_anual=13.75,
            tr_mensal=0,
            meses=12,
            data_inicial="17/12/2026"
        )


def test_poupanca_regime_antigo():

    with pytest.raises(ValueError):

        simular_poupanca(
            capital=1000,
            aporte=0,
            selic_anual=13.75,
            tr_mensal=0,
            meses=12,
            data_inicial=date(2012, 5, 3)
        )


def test_primeira_data_regime_novo():

    resultado = simular_poupanca(
        capital=1000,
        aporte=0,
        selic_anual=13.75,
        tr_mensal=0,
        meses=12,
        data_inicial=date(2012, 5, 4)
    )

    assert resultado["patrimonio_liquido"] > 1000


@pytest.mark.parametrize(
    "capital, aporte, meses",
    [
        (-1000, 0, 12),
        (1000, -100, 12),
        (1000, 0, 0),
        (1000, 0, -1),
        (1000, 0, 1.5)
    ]
)
def test_parametros_invalidos(
    capital,
    aporte,
    meses
):

    with pytest.raises(ValueError):

        simular_poupanca(
            capital=capital,
            aporte=aporte,
            selic_anual=13.75,
            tr_mensal=0,
            meses=meses
        )
