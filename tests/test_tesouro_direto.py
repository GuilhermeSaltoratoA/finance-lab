
from datetime import date

import pytest

from src.tesouro_direto import (
    TAXA_CUSTODIA_B3,
    LIMITE_ISENCAO_SELIC,
    calcular_tesouro_selic,
    calcular_tesouro_prefixado,
    calcular_tesouro_ipca,
    calcular_base_custodia,
    calcular_custodia,
    calcular_taxa_administrativa,
    simular_tesouro_direto
)


# ==========================================
# CONFIGURAÇÕES PADRÃO
# ==========================================

def test_taxa_padrao_custodia():

    assert TAXA_CUSTODIA_B3 == 0.20


def test_limite_isencao_selic():

    assert LIMITE_ISENCAO_SELIC == 10000


# ==========================================
# RENTABILIDADE DO TESOURO SELIC
# ==========================================

def test_tesouro_selic_sem_adicional():

    resultado = calcular_tesouro_selic(13.75)

    assert resultado == pytest.approx(13.75)


def test_tesouro_selic_com_adicional():

    resultado = calcular_tesouro_selic(
        selic_anual=13.75,
        taxa_adicional=0.1
    )

    assert resultado == pytest.approx(13.86375)


def test_tesouro_selic_com_desagio():

    resultado = calcular_tesouro_selic(
        selic_anual=13.75,
        taxa_adicional=-0.1
    )

    assert resultado == pytest.approx(13.63625)


# ==========================================
# RENTABILIDADE PREFIXADA
# ==========================================

@pytest.mark.parametrize(
    "taxa",
    [0, 5, 10, 12, 15, 20]
)
def test_tesouro_prefixado(taxa):

    assert calcular_tesouro_prefixado(taxa) == taxa


# ==========================================
# RENTABILIDADE IPCA+
# ==========================================

def test_tesouro_ipca():

    resultado = calcular_tesouro_ipca(
        ipca_anual=4.5,
        taxa_real=6
    )

    assert resultado == pytest.approx(10.77)


def test_tesouro_ipca_negativo():

    resultado = calcular_tesouro_ipca(
        ipca_anual=-2,
        taxa_real=6
    )

    assert resultado == pytest.approx(3.88)


def test_tesouro_ipca_zero():

    resultado = calcular_tesouro_ipca(
        ipca_anual=0,
        taxa_real=6
    )

    assert resultado == pytest.approx(6)


# ==========================================
# BASE DE CÁLCULO DA CUSTÓDIA
# ==========================================

@pytest.mark.parametrize(
    "patrimonio, esperado",
    [
        (0, 0),
        (5000, 0),
        (9999, 0),
        (10000, 0),
        (10001, 1),
        (15000, 5000),
        (20000, 10000)
    ]
)
def test_base_custodia_selic(
    patrimonio,
    esperado
):

    resultado = calcular_base_custodia(
        modalidade="Tesouro Selic",
        patrimonio=patrimonio
    )

    assert resultado == esperado


@pytest.mark.parametrize(
    "modalidade",
    [
        "Tesouro Prefixado",
        "Tesouro IPCA+"
    ]
)
def test_base_custodia_integral(modalidade):

    resultado = calcular_base_custodia(
        modalidade=modalidade,
        patrimonio=10000
    )

    assert resultado == 10000


# ==========================================
# SALDO EXTERNO DO TESOURO SELIC
# ==========================================

@pytest.mark.parametrize(
    "saldo_externo, esperado",
    [
        (0, 0),
        (2000, 0),
        (5000, 3000),
        (10000, 8000),
        (15000, 8000)
    ]
)
def test_isencao_com_saldo_externo(
    saldo_externo,
    esperado
):

    resultado = calcular_base_custodia(
        modalidade="Tesouro Selic",
        patrimonio=8000,
        saldo_selic_externo=saldo_externo
    )

    assert resultado == esperado


# ==========================================
# CÁLCULO DA TAXA DE CUSTÓDIA
# ==========================================

@pytest.mark.parametrize(
    "patrimonio, esperado",
    [
        (5000, 0),
        (10000, 0),
        (15000, 10),
        (20000, 20),
        (50000, 80)
    ]
)
def test_custodia_tesouro_selic(
    patrimonio,
    esperado
):

    resultado = calcular_custodia(
        modalidade="Tesouro Selic",
        patrimonio=patrimonio
    )

    assert resultado == pytest.approx(esperado)


@pytest.mark.parametrize(
    "modalidade",
    [
        "Tesouro Prefixado",
        "Tesouro IPCA+"
    ]
)
def test_custodia_integral(modalidade):

    resultado = calcular_custodia(
        modalidade=modalidade,
        patrimonio=10000,
        dias=365
    )

    assert resultado == pytest.approx(20)


def test_custodia_proporcional():

    resultado = calcular_custodia(
        modalidade="Tesouro Prefixado",
        patrimonio=10000,
        dias=30
    )

    esperado = 20 * 30 / 365

    assert resultado == pytest.approx(esperado)


def test_custodia_taxa_zero():

    resultado = calcular_custodia(
        modalidade="Tesouro Prefixado",
        patrimonio=10000,
        taxa_custodia=0
    )

    assert resultado == 0


def test_custodia_prazo_zero():

    resultado = calcular_custodia(
        modalidade="Tesouro Prefixado",
        patrimonio=10000,
        dias=0
    )

    assert resultado == 0


# ==========================================
# TAXA ADMINISTRATIVA
# ==========================================

def test_taxa_administrativa_zero():

    resultado = calcular_taxa_administrativa(
        patrimonio=10000,
        taxa_administrativa=0
    )

    assert resultado == 0


def test_taxa_administrativa_anual():

    resultado = calcular_taxa_administrativa(
        patrimonio=10000,
        taxa_administrativa=0.5,
        dias=365
    )

    assert resultado == pytest.approx(50)


def test_taxa_administrativa_proporcional():

    resultado = calcular_taxa_administrativa(
        patrimonio=10000,
        taxa_administrativa=0.5,
        dias=30
    )

    esperado = 50 * 30 / 365

    assert resultado == pytest.approx(esperado)


# ==========================================
# SIMULAÇÃO DO TESOURO PREFIXADO
# ==========================================

def test_simulacao_tesouro_prefixado():

    resultado = simular_tesouro_direto(
        modalidade="Tesouro Prefixado",
        capital=10000,
        aporte=0,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2026, 12, 17)
    )

    assert resultado["total_investido"] == 10000

    assert resultado["patrimonio_bruto"] == pytest.approx(
        11200
    )

    assert resultado["total_ir"] == pytest.approx(210)

    assert resultado["total_iof"] == 0

    assert resultado["total_custodia"] == pytest.approx(
        21.18,
        abs=0.01
    )

    assert resultado["patrimonio_liquido"] == pytest.approx(
        10968.82,
        abs=0.01
    )

    assert resultado["rendimento_liquido"] == pytest.approx(
        968.82,
        abs=0.01
    )


# ==========================================
# SIMULAÇÃO DO TESOURO SELIC
# ==========================================

def test_simulacao_selic_isento_custodia():

    resultado = simular_tesouro_direto(
        modalidade="Tesouro Selic",
        capital=5000,
        aporte=0,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2026, 12, 17)
    )

    assert resultado["total_custodia"] == 0

    assert resultado["patrimonio_bruto"] == pytest.approx(
        5600
    )

    assert resultado["total_ir"] == pytest.approx(105)

    assert resultado["patrimonio_liquido"] == pytest.approx(
        5495
    )


def test_simulacao_selic_acima_limite():

    resultado = simular_tesouro_direto(
        modalidade="Tesouro Selic",
        capital=20000,
        aporte=0,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2026, 12, 17)
    )

    assert resultado["total_custodia"] > 0


def test_simulacao_selic_ultrapassa_limite():

    resultado = simular_tesouro_direto(
        modalidade="Tesouro Selic",
        capital=9900,
        aporte=0,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2026, 12, 17)
    )

    assert resultado["total_custodia"] > 0


def test_simulacao_selic_saldo_externo():

    resultado = simular_tesouro_direto(
        modalidade="Tesouro Selic",
        capital=5000,
        aporte=0,
        taxa_anual=12,
        meses=12,
        saldo_selic_externo=10000,
        data_inicial=date(2026, 12, 17)
    )

    assert resultado["total_custodia"] > 0


# ==========================================
# SIMULAÇÃO DO TESOURO IPCA+
# ==========================================

def test_simulacao_tesouro_ipca():

    taxa = calcular_tesouro_ipca(
        ipca_anual=4.5,
        taxa_real=6
    )

    resultado = simular_tesouro_direto(
        modalidade="Tesouro IPCA+",
        capital=10000,
        aporte=0,
        taxa_anual=taxa,
        meses=12,
        data_inicial=date(2026, 12, 17)
    )

    assert resultado["patrimonio_bruto"] == pytest.approx(
        11077
    )

    assert resultado["total_ir"] == pytest.approx(
        188.475
    )

    assert resultado["total_custodia"] > 0


# ==========================================
# APORTES MENSAIS
# ==========================================

@pytest.mark.parametrize(
    "modalidade",
    [
        "Tesouro Selic",
        "Tesouro Prefixado",
        "Tesouro IPCA+"
    ]
)
def test_simulacao_com_aportes(modalidade):

    resultado = simular_tesouro_direto(
        modalidade=modalidade,
        capital=10000,
        aporte=500,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2026, 12, 17)
    )

    assert resultado["total_investido"] == 16000

    assert len(resultado["historico"]) == 13

    assert len(
        resultado["detalhamento_aportes"]
    ) == 13

    assert resultado["patrimonio_bruto"] > 16000


def test_aporte_final_sem_custodia():

    resultado = simular_tesouro_direto(
        modalidade="Tesouro Prefixado",
        capital=0,
        aporte=1000,
        taxa_anual=12,
        meses=1,
        data_inicial=date(2026, 12, 17)
    )

    assert resultado["total_investido"] == 1000
    assert resultado["total_custodia"] == 0
    assert resultado["total_ir"] == 0
    assert resultado["patrimonio_liquido"] == 1000


# ==========================================
# SIMULAÇÃO COM TAXA ADMINISTRATIVA
# ==========================================

def test_simulacao_com_taxa_administrativa():

    resultado = simular_tesouro_direto(
        modalidade="Tesouro Prefixado",
        capital=10000,
        aporte=0,
        taxa_anual=12,
        meses=12,
        taxa_administrativa=0.5,
        data_inicial=date(2026, 12, 17)
    )

    assert resultado["total_administracao"] > 0

    assert resultado["total_custos"] == pytest.approx(
        resultado["total_custodia"]
        + resultado["total_administracao"]
    )


# ==========================================
# CONSISTÊNCIA DOS RESULTADOS
# ==========================================

@pytest.mark.parametrize(
    "modalidade",
    [
        "Tesouro Selic",
        "Tesouro Prefixado",
        "Tesouro IPCA+"
    ]
)
def test_consistencia_financeira(modalidade):

    resultado = simular_tesouro_direto(
        modalidade=modalidade,
        capital=10000,
        aporte=500,
        taxa_anual=12,
        meses=24,
        taxa_administrativa=0.2,
        data_inicial=date(2026, 12, 17)
    )

    assert resultado["patrimonio_liquido"] == pytest.approx(
        resultado["patrimonio_bruto"]
        - resultado["total_impostos"]
        - resultado["total_custos"]
    )

    assert resultado["rendimento_liquido"] == pytest.approx(
        resultado["patrimonio_liquido"]
        - resultado["total_investido"]
    )

    assert resultado["total_descontos"] == pytest.approx(
        resultado["total_impostos"]
        + resultado["total_custos"]
    )


def test_historico_custos_acumulados():

    resultado = simular_tesouro_direto(
        modalidade="Tesouro Prefixado",
        capital=10000,
        aporte=500,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2026, 12, 17)
    )

    historico = resultado["historico"]

    assert historico[0]["Total de custos"] == 0

    for anterior, atual in zip(
        historico,
        historico[1:]
    ):

        assert (
            atual["Total de custos"]
            >= anterior["Total de custos"]
        )

    assert historico[-1]["Total de custos"] == pytest.approx(
        resultado["total_custos"]
    )


def test_marcacao_a_mercado_nao_simulada():

    resultado = simular_tesouro_direto(
        modalidade="Tesouro Prefixado",
        capital=10000,
        aporte=0,
        taxa_anual=12,
        meses=12
    )

    assert resultado["marcacao_a_mercado"] is False


# ==========================================
# CASOS EXTREMOS
# ==========================================

def test_simulacao_capital_zero():

    resultado = simular_tesouro_direto(
        modalidade="Tesouro Prefixado",
        capital=0,
        aporte=0,
        taxa_anual=12,
        meses=12
    )

    assert resultado["patrimonio_liquido"] == 0
    assert resultado["total_custos"] == 0
    assert resultado["total_impostos"] == 0


def test_simulacao_taxa_zero():

    resultado = simular_tesouro_direto(
        modalidade="Tesouro Prefixado",
        capital=10000,
        aporte=0,
        taxa_anual=0,
        meses=12,
        data_inicial=date(2026, 12, 17)
    )

    assert resultado["patrimonio_bruto"] == 10000
    assert resultado["total_ir"] == 0

    assert resultado["total_custodia"] == pytest.approx(
        20
    )

    assert resultado["patrimonio_liquido"] == pytest.approx(
        9980
    )


def test_simulacao_sem_custos():

    resultado = simular_tesouro_direto(
        modalidade="Tesouro Prefixado",
        capital=10000,
        aporte=0,
        taxa_anual=12,
        meses=12,
        taxa_custodia=0,
        taxa_administrativa=0,
        data_inicial=date(2026, 12, 17)
    )

    assert resultado["total_custos"] == 0

    assert resultado["patrimonio_liquido"] == pytest.approx(
        10990
    )


# ==========================================
# VALIDAÇÃO DE ENTRADAS
# ==========================================

def test_modalidade_invalida():

    with pytest.raises(ValueError):

        simular_tesouro_direto(
            modalidade="Tesouro inexistente",
            capital=10000,
            aporte=0,
            taxa_anual=12,
            meses=12
        )


@pytest.mark.parametrize(
    "valor",
    [
        -1,
        float("nan"),
        float("inf"),
        float("-inf")
    ]
)
def test_patrimonio_invalido(valor):

    with pytest.raises(ValueError):

        calcular_base_custodia(
            modalidade="Tesouro Selic",
            patrimonio=valor
        )


@pytest.mark.parametrize(
    "valor",
    [
        -1,
        float("nan"),
        float("inf")
    ]
)
def test_saldo_externo_invalido(valor):

    with pytest.raises(ValueError):

        calcular_base_custodia(
            modalidade="Tesouro Selic",
            patrimonio=10000,
            saldo_selic_externo=valor
        )


@pytest.mark.parametrize(
    "taxa",
    [
        -1,
        101,
        float("nan"),
        float("inf")
    ]
)
def test_taxa_custodia_invalida(taxa):

    with pytest.raises(ValueError):

        calcular_custodia(
            modalidade="Tesouro Prefixado",
            patrimonio=10000,
            taxa_custodia=taxa
        )


@pytest.mark.parametrize(
    "taxa",
    [
        -1,
        101,
        float("nan"),
        float("inf")
    ]
)
def test_taxa_administrativa_invalida(taxa):

    with pytest.raises(ValueError):

        calcular_taxa_administrativa(
            patrimonio=10000,
            taxa_administrativa=taxa
        )


@pytest.mark.parametrize(
    "dias",
    [-1, 1.5, None, "365"]
)
def test_prazo_custodia_invalido(dias):

    with pytest.raises(ValueError):

        calcular_custodia(
            modalidade="Tesouro Prefixado",
            patrimonio=10000,
            dias=dias
        )


@pytest.mark.parametrize(
    "dias",
    [-1, 1.5, None, "365"]
)
def test_prazo_administracao_invalido(dias):

    with pytest.raises(ValueError):

        calcular_taxa_administrativa(
            patrimonio=10000,
            taxa_administrativa=0.5,
            dias=dias
        )
