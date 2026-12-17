
from datetime import date, datetime

import pytest

from src.comparador import (
    MODALIDADES_COMPARADOR,
    MINIMO_INVESTIMENTOS,
    MAXIMO_INVESTIMENTOS,
    validar_investimentos,
    obter_parametro,
    calcular_taxa_investimento,
    simular_investimento,
    classificar_investimentos,
    consolidar_historicos,
    comparar_investimentos
)


DATA_INICIAL = date(2026, 12, 17)


# ==========================================
# CONFIGURAÇÕES AUXILIARES
# ==========================================

def criar_cdb(nome="CDB", taxa=12):

    return {
        "nome": nome,
        "modalidade": "CDB prefixado",
        "taxa_anual": taxa
    }


def comparar(investimentos, **kwargs):

    parametros = {
        "capital": 10000,
        "aporte": 0,
        "meses": 12,
        "data_inicial": DATA_INICIAL
    }

    parametros.update(kwargs)

    return comparar_investimentos(
        investimentos=investimentos,
        **parametros
    )


# ==========================================
# CONFIGURAÇÕES DO COMPARADOR
# ==========================================

def test_configuracoes():

    assert len(MODALIDADES_COMPARADOR) == 10
    assert MINIMO_INVESTIMENTOS == 2
    assert MAXIMO_INVESTIMENTOS == 10


@pytest.mark.parametrize("quantidade", [2, 3, 5, 10])
def test_quantidade_valida(quantidade):

    investimentos = [
        criar_cdb(f"CDB {i}")
        for i in range(quantidade)
    ]

    validar_investimentos(investimentos)


def test_investimentos_em_tupla():

    validar_investimentos((
        criar_cdb("Banco A"),
        criar_cdb("Banco B")
    ))


@pytest.mark.parametrize("quantidade", [0, 1, 11, 20])
def test_quantidade_invalida(quantidade):

    investimentos = [
        criar_cdb(f"CDB {i}")
        for i in range(quantidade)
    ]

    with pytest.raises(ValueError):

        validar_investimentos(investimentos)


@pytest.mark.parametrize(
    "investimentos",
    [None, "CDB", 100, {}]
)
def test_lista_invalida(investimentos):

    with pytest.raises(ValueError):

        validar_investimentos(investimentos)


def test_configuracao_invalida():

    with pytest.raises(ValueError):

        validar_investimentos([
            criar_cdb(),
            "Investimento inválido"
        ])


def test_modalidade_invalida():

    with pytest.raises(ValueError):

        validar_investimentos([
            criar_cdb(),
            {"modalidade": "Inexistente"}
        ])


@pytest.mark.parametrize("nome", ["", "   ", None, 123])
def test_nome_invalido(nome):

    with pytest.raises(ValueError):

        validar_investimentos([
            criar_cdb("Banco A"),
            criar_cdb(nome)
        ])


@pytest.mark.parametrize(
    "nome",
    ["Banco A", "banco a", " Banco A "]
)
def test_nomes_duplicados(nome):

    with pytest.raises(ValueError):

        validar_investimentos([
            criar_cdb("Banco A"),
            criar_cdb(nome)
        ])


# ==========================================
# VALIDAÇÃO DOS PARÂMETROS
# ==========================================

@pytest.mark.parametrize("valor", [0, 5, 12, -5, 100])
def test_parametro_valido(valor):

    assert obter_parametro(
        {"taxa": valor},
        "taxa"
    ) == valor


def test_parametro_ausente():

    with pytest.raises(ValueError):

        obter_parametro({}, "taxa")


@pytest.mark.parametrize(
    "valor",
    [
        None,
        True,
        False,
        "12",
        float("nan"),
        float("inf"),
        float("-inf")
    ]
)
def test_parametro_invalido(valor):

    with pytest.raises(ValueError):

        obter_parametro(
            {"taxa": valor},
            "taxa"
        )


# ==========================================
# RENTABILIDADE POR MODALIDADE
# ==========================================

@pytest.mark.parametrize(
    "modalidade",
    ["CDB pós-fixado", "LCI", "LCA"]
)
def test_rentabilidade_cdi(modalidade):

    resultado = calcular_taxa_investimento({
        "modalidade": modalidade,
        "cdi_anual": 13.65,
        "percentual_cdi": 100
    })

    assert resultado == pytest.approx(13.65)


@pytest.mark.parametrize(
    "modalidade",
    [
        "CDB prefixado",
        "Tesouro Prefixado",
        "Personalizado"
    ]
)
def test_rentabilidade_prefixada(modalidade):

    resultado = calcular_taxa_investimento({
        "modalidade": modalidade,
        "taxa_anual": 12
    })

    assert resultado == pytest.approx(12)


@pytest.mark.parametrize(
    "modalidade",
    ["CDB IPCA+", "Tesouro IPCA+"]
)
def test_rentabilidade_ipca(modalidade):

    resultado = calcular_taxa_investimento({
        "modalidade": modalidade,
        "ipca_anual": 4.5,
        "taxa_real": 6
    })

    assert resultado == pytest.approx(10.77)


def test_rentabilidade_tesouro_selic():

    resultado = calcular_taxa_investimento({
        "modalidade": "Tesouro Selic",
        "selic_anual": 13.75
    })

    assert resultado == pytest.approx(13.75)


def test_tesouro_selic_com_adicional():

    resultado = calcular_taxa_investimento({
        "modalidade": "Tesouro Selic",
        "selic_anual": 13.75,
        "taxa_adicional": 0.1
    })

    assert resultado == pytest.approx(13.86375)


def test_modalidade_sem_calculo():

    with pytest.raises(ValueError):

        calcular_taxa_investimento({
            "modalidade": "Inexistente"
        })


# ==========================================
# COMPARAÇÃO ENTRE MODALIDADES
# ==========================================

def test_comparacao_tres_modalidades():

    resultado = comparar([
        {
            "modalidade": "CDB prefixado",
            "taxa_anual": 12
        },
        {
            "modalidade": "Tesouro Prefixado",
            "taxa_anual": 12
        },
        {
            "modalidade": "Poupança",
            "selic_anual": 13.75,
            "tr_mensal": 0.169
        }
    ])

    classificacao = resultado["classificacao"]

    assert resultado["quantidade_investimentos"] == 3

    assert classificacao[0]["nome"] == "CDB prefixado"

    assert classificacao[1]["nome"] == "Tesouro Prefixado"

    assert classificacao[2]["nome"] == "Poupança"

    assert classificacao[0]["patrimonio_liquido"] == (
        pytest.approx(10990)
    )

    assert classificacao[1]["patrimonio_liquido"] == (
        pytest.approx(10968.82, abs=0.01)
    )

    assert classificacao[2]["patrimonio_liquido"] == (
        pytest.approx(10834.10, abs=0.01)
    )

    assert resultado["diferenca_patrimonial"] == (
        pytest.approx(155.90, abs=0.01)
    )


# ==========================================
# COMPARAÇÃO DA MESMA MODALIDADE
# ==========================================

def test_comparacao_cdbs_com_aportes():

    resultado = comparar(
        [
            {
                "nome": "CDB Banco A",
                "modalidade": "CDB pós-fixado",
                "cdi_anual": 13.65,
                "percentual_cdi": 100
            },
            {
                "nome": "CDB Banco B",
                "modalidade": "CDB pós-fixado",
                "cdi_anual": 13.65,
                "percentual_cdi": 110
            }
        ],
        aporte=500
    )

    classificacao = resultado["classificacao"]

    assert resultado["total_investido"] == 16000

    assert classificacao[0]["nome"] == "CDB Banco B"

    assert classificacao[1]["nome"] == "CDB Banco A"

    assert classificacao[0]["patrimonio_liquido"] == (
        pytest.approx(17568.63, abs=0.01)
    )

    assert classificacao[1]["patrimonio_liquido"] == (
        pytest.approx(17417.45, abs=0.01)
    )

    assert resultado["diferenca_patrimonial"] == (
        pytest.approx(151.18, abs=0.01)
    )


# ==========================================
# LCI E LCA
# CENÁRIOS TRIBUTÁRIOS EXPERIMENTAIS
# ==========================================

@pytest.mark.parametrize("modalidade", ["LCI", "LCA"])
def test_tributacao_experimental(modalidade):

    resultado = comparar([
        criar_cdb(),
        {
            "modalidade": modalidade,
            "cdi_anual": 13.65,
            "percentual_cdi": 90
        }
    ])

    assert resultado["possui_tributacao_experimental"]

    titulo = next(
        item
        for item in resultado["resultados"]
        if item["modalidade"] == modalidade
    )

    assert titulo["tributacao_experimental"] is True


def test_sem_tributacao_experimental():

    resultado = comparar([
        criar_cdb("Banco A"),
        criar_cdb("Banco B")
    ])

    assert resultado[
        "possui_tributacao_experimental"
    ] is False


def test_lci_com_datas_originais():

    resultado = comparar(
        [
            criar_cdb(),
            {
                "modalidade": "LCI",
                "cdi_anual": 13.65,
                "percentual_cdi": 90,
                "data_emissao": date(2026, 12, 1),
                "data_integralizacao": date(2026, 12, 1)
            }
        ],
        data_inicial=date(2027, 1, 17)
    )

    lci = next(
        item
        for item in resultado["resultados"]
        if item["modalidade"] == "LCI"
    )

    assert lci["total_ir"] == 0


# ==========================================
# INVESTIMENTO PERSONALIZADO
# ==========================================

def test_personalizado_isento():

    resultado = comparar([
        criar_cdb(),
        {
            "modalidade": "Personalizado",
            "taxa_anual": 12,
            "isento_ir": True,
            "isento_iof": True
        }
    ])

    personalizado = resultado["maior_resultado"]

    assert personalizado["modalidade"] == "Personalizado"

    assert personalizado["patrimonio_liquido"] == (
        pytest.approx(11200)
    )

    assert personalizado["total_ir"] == 0


def test_personalizado_aliquota_fixa():

    resultado = comparar([
        criar_cdb(),
        {
            "modalidade": "Personalizado",
            "taxa_anual": 12,
            "aliquota_ir_fixa": 10
        }
    ])

    personalizado = resultado["maior_resultado"]

    assert personalizado["total_ir"] == pytest.approx(120)

    assert personalizado["patrimonio_liquido"] == (
        pytest.approx(11080)
    )


# ==========================================
# CUSTOS DO TESOURO DIRETO
# ==========================================

def test_tesouro_com_taxa_administrativa():

    resultado = comparar([
        criar_cdb(),
        {
            "modalidade": "Tesouro Prefixado",
            "taxa_anual": 12,
            "taxa_administrativa": 0.5
        }
    ])

    tesouro = next(
        item
        for item in resultado["resultados"]
        if item["modalidade"] == "Tesouro Prefixado"
    )

    assert tesouro["total_administracao"] > 0

    assert tesouro["total_custos"] > 0


def test_tesouro_selic_saldo_externo():

    resultado = comparar(
        [
            criar_cdb(),
            {
                "modalidade": "Tesouro Selic",
                "selic_anual": 12,
                "saldo_selic_externo": 10000
            }
        ],
        capital=5000
    )

    tesouro = next(
        item
        for item in resultado["resultados"]
        if item["modalidade"] == "Tesouro Selic"
    )

    assert tesouro["total_custodia"] > 0


def test_tesouro_sem_custodia():

    resultado = comparar([
        criar_cdb(),
        {
            "modalidade": "Tesouro Prefixado",
            "taxa_anual": 12,
            "taxa_custodia": 0
        }
    ])

    assert len(resultado["lideres"]) == 2


# ==========================================
# CLASSIFICAÇÃO E EMPATES
# ==========================================

def test_classificacao_decrescente():

    resultado = comparar([
        criar_cdb("Banco A", 8),
        criar_cdb("Banco B", 15),
        criar_cdb("Banco C", 12)
    ])

    assert [
        item["nome"]
        for item in resultado["classificacao"]
    ] == [
        "Banco B",
        "Banco C",
        "Banco A"
    ]


def test_empate():

    resultado = comparar([
        criar_cdb("Banco B"),
        criar_cdb("Banco A")
    ])

    assert resultado["lideres"] == [
        "Banco A",
        "Banco B"
    ]

    assert resultado["diferenca_patrimonial"] == 0

    assert [
        item["posicao"]
        for item in resultado["classificacao"]
    ] == [1, 1]


def test_empate_com_terceiro_lugar():

    resultado = comparar([
        criar_cdb("Banco A", 12),
        criar_cdb("Banco B", 12),
        criar_cdb("Banco C", 8)
    ])

    assert [
        item["posicao"]
        for item in resultado["classificacao"]
    ] == [1, 1, 3]


def test_classificacao_vazia():

    assert classificar_investimentos([]) == []


def test_diferenca_para_lider():

    resultado = comparar([
        criar_cdb("Banco A", 12),
        criar_cdb("Banco B", 10)
    ])

    primeiro, segundo = resultado["classificacao"]

    assert primeiro[
        "diferenca_para_maior_resultado"
    ] == 0

    assert segundo[
        "diferenca_para_maior_resultado"
    ] == pytest.approx(
        primeiro["patrimonio_liquido"]
        - segundo["patrimonio_liquido"]
    )


# ==========================================
# HISTÓRICO CONSOLIDADO
# ==========================================

def test_historico_comparativo():

    resultado = comparar([
        criar_cdb("Banco A"),
        criar_cdb("Banco B")
    ])

    historico = resultado["historico"]

    assert len(historico) == 26

    assert {
        item["Investimento"]
        for item in historico
    } == {
        "Banco A",
        "Banco B"
    }


def test_historico_vazio():

    assert consolidar_historicos([]) == []


def test_historico_com_custos():

    resultado = comparar([
        criar_cdb(),
        {
            "modalidade": "Tesouro Prefixado",
            "taxa_anual": 12
        }
    ])

    historico = [
        item
        for item in resultado["historico"]
        if item["Modalidade"] == "Tesouro Prefixado"
    ]

    assert historico[0]["Total de custos"] == 0

    assert historico[-1]["Total de custos"] > 0


# ==========================================
# CONSISTÊNCIA FINANCEIRA
# ==========================================

def test_consistencia_resultados():

    resultado = comparar(
        [
            criar_cdb(),
            {
                "modalidade": "Tesouro Prefixado",
                "taxa_anual": 12
            },
            {
                "modalidade": "Poupança",
                "selic_anual": 13.75,
                "tr_mensal": 0.169
            }
        ],
        aporte=500
    )

    for item in resultado["resultados"]:

        assert item["total_investido"] == 16000

        assert item["patrimonio_liquido"] == (
            pytest.approx(
                item["patrimonio_bruto"]
                - item["total_impostos"]
                - item["total_custos"]
            )
        )

        assert item["rendimento_liquido"] == (
            pytest.approx(
                item["patrimonio_liquido"]
                - item["total_investido"]
            )
        )

        assert item["total_descontos"] == (
            pytest.approx(
                item["total_impostos"]
                + item["total_custos"]
            )
        )


def test_retorno_sobre_capital():

    resultado = comparar([
        criar_cdb("Banco A"),
        criar_cdb("Banco B")
    ])

    assert resultado["maior_resultado"][
        "retorno_sobre_capital_investido"
    ] == pytest.approx(9.9)


def test_capital_zero():

    resultado = comparar(
        [
            criar_cdb("Banco A"),
            criar_cdb("Banco B")
        ],
        capital=0,
        aporte=0
    )

    assert resultado["total_investido"] == 0

    assert resultado["diferenca_patrimonial"] == 0

    for item in resultado["resultados"]:

        assert item["patrimonio_liquido"] == 0

        assert item[
            "retorno_sobre_capital_investido"
        ] == 0


def test_apenas_aportes():

    resultado = comparar(
        [
            criar_cdb("Banco A"),
            criar_cdb("Banco B")
        ],
        capital=0,
        aporte=500
    )

    assert resultado["total_investido"] == 6000


# ==========================================
# VALIDAÇÃO DE DATAS
# ==========================================

def test_data_inicial_automatica():

    resultado = comparar(
        [
            criar_cdb("Banco A"),
            criar_cdb("Banco B")
        ],
        data_inicial=None
    )

    assert resultado["data_inicial"] == date.today()


@pytest.mark.parametrize(
    "data_invalida",
    [
        "17/12/2026",
        123,
        datetime(2026, 12, 17)
    ]
)
def test_data_inicial_invalida(data_invalida):

    with pytest.raises(ValueError):

        comparar(
            [
                criar_cdb("Banco A"),
                criar_cdb("Banco B")
            ],
            data_inicial=data_invalida
        )


@pytest.mark.parametrize(
    "parametros",
    [
        {"capital": -1000},
        {"aporte": -100},
        {"meses": 0},
        {"meses": -1},
        {"meses": 1.5}
    ]
)
def test_parametros_compartilhados_invalidos(parametros):

    with pytest.raises(ValueError):

        comparar(
            [
                criar_cdb("Banco A"),
                criar_cdb("Banco B")
            ],
            **parametros
        )


# ==========================================
# SIMULAÇÃO INDIVIDUAL
# ==========================================

def test_simulacao_individual():

    resultado = simular_investimento(
        investimento=criar_cdb("Banco A"),
        capital=10000,
        aporte=0,
        meses=12,
        data_inicial=DATA_INICIAL
    )

    assert resultado["nome"] == "Banco A"

    assert resultado["modalidade"] == "CDB prefixado"

    assert resultado["total_custos"] == 0

    assert resultado["total_custodia"] == 0

    assert resultado["total_administracao"] == 0

    assert resultado["patrimonio_liquido"] == (
        pytest.approx(10990)
    )


# ==========================================
# LIMITE MÁXIMO DE INVESTIMENTOS
# ==========================================

def test_comparacao_dez_investimentos():

    investimentos = [
        criar_cdb(
            nome=f"Banco {i}",
            taxa=10 + i
        )
        for i in range(10)
    ]

    resultado = comparar(investimentos)

    assert resultado["quantidade_investimentos"] == 10

    assert resultado["maior_resultado"]["nome"] == (
        "Banco 9"
    )

    assert resultado["menor_resultado"]["nome"] == (
        "Banco 0"
    )

    assert len(resultado["historico"]) == 130
