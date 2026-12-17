
from datetime import date, datetime

import pytest

from src.tributacao import (
    identificar_regime_ir,
    calcular_tributacao
)

from src.renda_fixa import (
    simular_renda_fixa,
    calcular_pos_fixado,
    obter_regime_aporte
)


# ==========================================
# REGIME TRIBUTÁRIO ANTERIOR
# ==========================================

@pytest.mark.parametrize(
    "modalidade",
    ["LCI", "LCA", "CRI", "CRA", "LIG"]
)
def test_titulos_isentos_ate_2026(modalidade):

    resultado = identificar_regime_ir(
        modalidade,
        date(2026, 12, 31),
        date(2026, 12, 31)
    )

    assert resultado["regime"] == "isento"
    assert resultado["aliquota_fixa"] == 0.0


# ==========================================
# NOVO REGIME TRIBUTÁRIO
# ==========================================

@pytest.mark.parametrize(
    "modalidade",
    ["LCI", "LCA", "CRI", "CRA", "LIG"]
)
def test_titulos_tributados_em_2027(modalidade):

    resultado = identificar_regime_ir(
        modalidade,
        date(2027, 1, 1),
        date(2027, 1, 1)
    )

    assert resultado["regime"] == "fixo"
    assert resultado["aliquota_fixa"] == 5.0


def test_emissao_2026_integralizacao_2027():

    resultado = identificar_regime_ir(
        "LCI",
        date(2026, 12, 31),
        date(2027, 1, 1)
    )

    assert resultado["regime"] == "fixo"
    assert resultado["aliquota_fixa"] == 5.0


# ==========================================
# REGIME REGRESSIVO
# ==========================================

@pytest.mark.parametrize(
    "modalidade",
    [
        "CDB",
        "CDB pós-fixado",
        "CDB prefixado",
        "CDB IPCA+",
        "Tesouro Direto",
        "Tesouro Selic",
        "Tesouro Prefixado",
        "Tesouro IPCA+"
    ]
)
def test_modalidades_regressivas(modalidade):

    resultado = identificar_regime_ir(
        modalidade
    )

    assert resultado["regime"] == "regressivo"
    assert resultado["aliquota_fixa"] is None


# ==========================================
# POUPANÇA
# ==========================================

@pytest.mark.parametrize(
    "modalidade",
    ["Poupança", "Poupanca"]
)
def test_poupanca_isenta(modalidade):

    resultado = identificar_regime_ir(
        modalidade
    )

    assert resultado["regime"] == "isento"
    assert resultado["aliquota_fixa"] == 0.0


# ==========================================
# CÁLCULO COM ALÍQUOTA FIXA
# ==========================================

def test_calculo_ir_cinco_porcento():

    resultado = calcular_tributacao(
        rendimento_bruto=1200,
        dias=365,
        aliquota_ir_fixa=5
    )

    assert resultado["regime_ir"] == "fixo"
    assert resultado["aliquota_ir"] == 5
    assert resultado["valor_ir"] == pytest.approx(60)
    assert resultado["valor_iof"] == 0

    assert resultado["rendimento_liquido"] == pytest.approx(
        1140
    )


@pytest.mark.parametrize(
    "dias",
    [30, 180, 181, 360, 361, 720, 721]
)
def test_aliquota_fixa_independente_do_prazo(dias):

    resultado = calcular_tributacao(
        rendimento_bruto=1000,
        dias=dias,
        aliquota_ir_fixa=5
    )

    assert resultado["aliquota_ir"] == 5
    assert resultado["valor_ir"] == pytest.approx(50)


def test_aliquota_fixa_zero():

    resultado = calcular_tributacao(
        rendimento_bruto=1000,
        dias=365,
        aliquota_ir_fixa=0
    )

    assert resultado["regime_ir"] == "isento"
    assert resultado["valor_ir"] == 0


def test_aliquota_fixa_com_iof():

    resultado = calcular_tributacao(
        rendimento_bruto=100,
        dias=15,
        aliquota_ir_fixa=5
    )

    assert resultado["valor_iof"] == pytest.approx(50)
    assert resultado["base_ir"] == pytest.approx(50)
    assert resultado["valor_ir"] == pytest.approx(2.5)

    assert resultado["rendimento_liquido"] == pytest.approx(
        47.5
    )


def test_aliquota_fixa_com_prejuizo():

    resultado = calcular_tributacao(
        rendimento_bruto=-100,
        dias=365,
        aliquota_ir_fixa=5
    )

    assert resultado["valor_ir"] == 0
    assert resultado["total_impostos"] == 0
    assert resultado["rendimento_liquido"] == -100


# ==========================================
# SIMULAÇÕES DE LCI E LCA
# ==========================================

@pytest.mark.parametrize(
    "modalidade",
    ["LCI", "LCA"]
)
def test_simulacao_regime_anterior(modalidade):

    resultado = simular_renda_fixa(
        capital=10000,
        aporte=0,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2026, 12, 31),
        modalidade=modalidade,
        isento_iof=True
    )

    assert resultado["total_ir"] == 0

    assert resultado["patrimonio_liquido"] == pytest.approx(
        11200
    )

    assert resultado["regimes_tributarios"] == [
        "isento"
    ]


@pytest.mark.parametrize(
    "modalidade",
    ["LCI", "LCA"]
)
def test_simulacao_novo_regime(modalidade):

    resultado = simular_renda_fixa(
        capital=10000,
        aporte=0,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2027, 1, 1),
        modalidade=modalidade,
        isento_iof=True
    )

    assert resultado["total_ir"] == pytest.approx(60)

    assert resultado["patrimonio_liquido"] == pytest.approx(
        11140
    )

    assert resultado["regimes_tributarios"] == [
        "fixo"
    ]


# ==========================================
# TRANSIÇÃO TRIBUTÁRIA POR APORTE
# ==========================================

def test_transicao_tributaria_por_aporte():

    resultado = simular_renda_fixa(
        capital=10000,
        aporte=500,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2026, 12, 17),
        modalidade="LCI",
        isento_iof=True
    )

    aportes = resultado["detalhamento_aportes"]

    assert len(aportes) == 13

    assert aportes[0]["Regime IR"] == "isento"
    assert aportes[0]["IR"] == 0

    for aporte in aportes[1:]:

        assert aporte["Regime IR"] == "fixo"
        assert aporte["Alíquota IR (%)"] == 5

    assert resultado["total_investido"] == 16000

    assert resultado["total_ir"] == pytest.approx(
        16.16,
        abs=0.01
    )

    assert resultado["patrimonio_liquido"] == pytest.approx(
        17507.09,
        abs=0.01
    )

    assert resultado["regimes_tributarios"] == [
        "fixo",
        "isento"
    ]


# ==========================================
# MERCADO SECUNDÁRIO
# ==========================================

def test_titulo_antigo_adquirido_em_2027():

    resultado = simular_renda_fixa(
        capital=10000,
        aporte=0,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2027, 1, 15),
        modalidade="LCI",
        data_emissao=date(2026, 12, 1),
        data_integralizacao=date(2026, 12, 1),
        isento_iof=True
    )

    assert resultado["total_ir"] == 0

    assert resultado["patrimonio_liquido"] == pytest.approx(
        11200
    )


def test_titulo_antigo_com_novos_aportes():

    resultado = simular_renda_fixa(
        capital=10000,
        aporte=500,
        taxa_anual=12,
        meses=12,
        data_inicial=date(2027, 1, 15),
        modalidade="LCI",
        data_emissao=date(2026, 12, 1),
        data_integralizacao=date(2026, 12, 1),
        isento_iof=True
    )

    aportes = resultado["detalhamento_aportes"]

    assert aportes[0]["Regime IR"] == "isento"

    for aporte in aportes[1:]:
        assert aporte["Regime IR"] == "fixo"


# ==========================================
# MODALIDADE PERSONALIZADA
# ==========================================

def test_regime_personalizado():

    resultado = obter_regime_aporte(
        modalidade="Personalizado",
        data_aporte=date(2027, 1, 1),
        aliquota_ir_fixa=10
    )

    assert resultado["isento_ir"] is False
    assert resultado["aliquota_ir_fixa"] == 10


# ==========================================
# VALIDAÇÃO DE ALÍQUOTAS
# ==========================================

@pytest.mark.parametrize(
    "aliquota",
    [
        -1,
        101,
        float("nan"),
        float("inf"),
        float("-inf")
    ]
)
def test_aliquota_fixa_invalida(aliquota):

    with pytest.raises(ValueError):

        calcular_tributacao(
            rendimento_bruto=1000,
            dias=365,
            aliquota_ir_fixa=aliquota
        )


def test_isencao_com_aliquota_positiva():

    with pytest.raises(ValueError):

        calcular_tributacao(
            rendimento_bruto=1000,
            dias=365,
            isento_ir=True,
            aliquota_ir_fixa=5
        )


# ==========================================
# VALIDAÇÃO DE DATAS
# ==========================================

@pytest.mark.parametrize(
    "emissao, integralizacao",
    [
        (None, date(2026, 12, 1)),
        (date(2026, 12, 1), None),
        ("01/12/2026", date(2026, 12, 1)),
        (date(2026, 12, 1), "01/12/2026"),
        (date(2027, 1, 1), date(2026, 12, 31))
    ]
)
def test_datas_tributarias_invalidas(
    emissao,
    integralizacao
):

    with pytest.raises(ValueError):

        identificar_regime_ir(
            "LCI",
            emissao,
            integralizacao
        )


@pytest.mark.parametrize(
    "datas",
    [
        {
            "data_emissao": "01/12/2026",
            "data_integralizacao": date(2026, 12, 1)
        },
        {
            "data_emissao": date(2026, 12, 1),
            "data_integralizacao": "01/12/2026"
        },
        {
            "data_emissao": date(2026, 12, 1)
        },
        {
            "data_integralizacao": date(2026, 12, 1)
        },
        {
            "data_emissao": date(2027, 2, 1),
            "data_integralizacao": date(2027, 2, 1)
        },
        {
            "data_emissao": date(2026, 12, 1),
            "data_integralizacao": date(2027, 2, 1)
        }
    ]
)
def test_simulacao_com_datas_invalidas(datas):

    with pytest.raises(ValueError):

        simular_renda_fixa(
            capital=10000,
            aporte=0,
            taxa_anual=12,
            meses=12,
            data_inicial=date(2027, 1, 1),
            modalidade="LCI",
            **datas
        )


def test_datetime_como_data_inicial():

    with pytest.raises(ValueError):

        simular_renda_fixa(
            capital=1000,
            aporte=0,
            taxa_anual=12,
            meses=12,
            data_inicial=datetime(2027, 1, 1)
        )


def test_modalidade_desconhecida():

    with pytest.raises(ValueError):

        identificar_regime_ir(
            "Investimento inexistente"
        )


# ==========================================
# PROTEÇÃO CONTRA TAXAS INVÁLIDAS
# ==========================================

def test_rendimento_diario_invalido():

    with pytest.raises(
        ValueError,
        match="Rendimento diário inválido"
    ):

        calcular_pos_fixado(
            cdi_anual=-99,
            percentual_cdi=100000
        )
