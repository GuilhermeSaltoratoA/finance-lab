
import pytest

from src.tributacao import (
    aliquota_ir,
    aliquota_iof,
    calcular_tributacao
)


@pytest.mark.parametrize(
    "dias, esperado",
    [
        (0, 22.5),
        (1, 22.5),
        (179, 22.5),
        (180, 22.5),
        (181, 20.0),
        (359, 20.0),
        (360, 20.0),
        (361, 17.5),
        (719, 17.5),
        (720, 17.5),
        (721, 15.0),
        (1000, 15.0)
    ]
)
def test_tabela_regressiva_ir(dias, esperado):

    assert aliquota_ir(dias) == esperado


@pytest.mark.parametrize(
    "dias, esperado",
    [
        (0, 100),
        (1, 96),
        (2, 93),
        (5, 83),
        (10, 66),
        (15, 50),
        (20, 33),
        (25, 16),
        (29, 3),
        (30, 0),
        (31, 0),
        (365, 0)
    ]
)
def test_tabela_regressiva_iof(dias, esperado):

    assert aliquota_iof(dias) == esperado


def test_imposto_de_renda():

    resultado = calcular_tributacao(
        rendimento_bruto=1200,
        dias=365
    )

    assert resultado["aliquota_ir"] == 17.5
    assert resultado["valor_ir"] == pytest.approx(210)
    assert resultado["valor_iof"] == 0
    assert resultado["rendimento_liquido"] == pytest.approx(990)


def test_iof_antes_do_ir():

    resultado = calcular_tributacao(
        rendimento_bruto=100,
        dias=15
    )

    assert resultado["valor_iof"] == pytest.approx(50)
    assert resultado["valor_ir"] == pytest.approx(11.25)
    assert resultado["total_impostos"] == pytest.approx(61.25)
    assert resultado["rendimento_liquido"] == pytest.approx(38.75)


def test_isencao_de_ir():

    resultado = calcular_tributacao(
        rendimento_bruto=1000,
        dias=365,
        isento_ir=True
    )

    assert resultado["valor_ir"] == 0
    assert resultado["rendimento_liquido"] == 1000


def test_isencao_de_iof():

    resultado = calcular_tributacao(
        rendimento_bruto=100,
        dias=15,
        isento_iof=True
    )

    assert resultado["valor_iof"] == 0
    assert resultado["valor_ir"] == pytest.approx(22.5)


def test_isencao_total():

    resultado = calcular_tributacao(
        rendimento_bruto=1000,
        dias=15,
        isento_ir=True,
        isento_iof=True
    )

    assert resultado["total_impostos"] == 0
    assert resultado["rendimento_liquido"] == 1000


def test_rendimento_zero():

    resultado = calcular_tributacao(
        rendimento_bruto=0,
        dias=365
    )

    assert resultado["total_impostos"] == 0
    assert resultado["rendimento_liquido"] == 0


def test_rendimento_negativo():

    resultado = calcular_tributacao(
        rendimento_bruto=-100,
        dias=365
    )

    assert resultado["total_impostos"] == 0
    assert resultado["rendimento_liquido"] == -100


@pytest.mark.parametrize(
    "dias",
    [-1, -30, 1.5, "365", None]
)
def test_prazo_invalido(dias):

    with pytest.raises(ValueError):
        calcular_tributacao(
            rendimento_bruto=100,
            dias=dias
        )


@pytest.mark.parametrize(
    "rendimento",
    [
        float("nan"),
        float("inf"),
        float("-inf")
    ]
)
def test_rendimento_invalido(rendimento):

    with pytest.raises(ValueError):
        calcular_tributacao(
            rendimento_bruto=rendimento,
            dias=365
        )
