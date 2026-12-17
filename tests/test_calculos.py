
import pytest

from src.calculos import juros_compostos


def test_juros_compostos_sem_aportes():

    montante, juros, historico = juros_compostos(
        capital=1000,
        taxa=1,
        meses=12
    )

    assert montante == pytest.approx(1126.82503)
    assert juros == pytest.approx(126.82503)
    assert len(historico) == 13


def test_juros_compostos_com_aportes():

    montante, juros, historico = juros_compostos(
        capital=1000,
        taxa=1,
        meses=12,
        aporte=200
    )

    esperado = (
        1000 * 1.01 ** 12
        + 200 * ((1.01 ** 12 - 1) / 0.01)
    )

    assert montante == pytest.approx(esperado)
    assert juros == pytest.approx(esperado - 3400)


def test_taxa_zero():

    montante, juros, _ = juros_compostos(
        capital=1000,
        taxa=0,
        meses=12,
        aporte=100
    )

    assert montante == pytest.approx(2200)
    assert juros == pytest.approx(0)


def test_capital_zero():

    montante, juros, _ = juros_compostos(
        capital=0,
        taxa=1,
        meses=12
    )

    assert montante == 0
    assert juros == 0


def test_prazo_zero():

    montante, juros, historico = juros_compostos(
        capital=1000,
        taxa=1,
        meses=0
    )

    assert montante == 1000
    assert juros == 0
    assert len(historico) == 1


def test_aporte_no_final_do_mes():

    montante, juros, _ = juros_compostos(
        capital=1000,
        taxa=10,
        meses=1,
        aporte=100
    )

    assert montante == pytest.approx(1200)
    assert juros == pytest.approx(100)


def test_historico_mensal():

    _, _, historico = juros_compostos(
        capital=1000,
        taxa=1,
        meses=12,
        aporte=100
    )

    assert historico[0]["Mês"] == 0
    assert historico[0]["Patrimônio"] == 1000

    assert historico[-1]["Mês"] == 12
    assert historico[-1]["Total investido"] == 2200


def test_taxa_negativa():

    montante, juros, _ = juros_compostos(
        capital=1000,
        taxa=-1,
        meses=12
    )

    esperado = 1000 * 0.99 ** 12

    assert montante == pytest.approx(esperado)
    assert juros < 0
