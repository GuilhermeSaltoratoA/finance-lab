
import math

from datetime import date

from src.renda_fixa import (
    adicionar_meses,
    validar_parametros,
    taxa_mensal_para_anual
)


# ==========================================
# CONFIGURAÇÕES DA POUPANÇA
# ==========================================

LIMITE_SELIC = 8.5

PERCENTUAL_SELIC = 70.0

TAXA_MENSAL_FIXA = 0.5

DATA_NOVA_POUPANCA = date(2012, 5, 4)


# ==========================================
# VALIDAÇÃO DOS INDICADORES
# ==========================================

def validar_indicador(valor, nome):

    if not math.isfinite(valor) or valor < 0:

        raise ValueError(
            f"{nome} inválida."
        )


# ==========================================
# REGRA DE REMUNERAÇÃO
# ==========================================

def identificar_regra_poupanca(selic_anual):

    validar_indicador(
        selic_anual,
        "Selic"
    )

    if selic_anual > LIMITE_SELIC:

        return {
            "regime": "taxa_fixa",
            "descricao": "0,5% ao mês + TR",
            "taxa_basica_mensal": TAXA_MENSAL_FIXA
        }

    taxa_anual = (
        selic_anual
        * PERCENTUAL_SELIC
        / 100
    )

    taxa_mensal = (
        (1 + taxa_anual / 100) ** (1 / 12)
        - 1
    ) * 100

    return {
        "regime": "percentual_selic",
        "descricao": "70% da Selic anual, mensalizada, + TR",
        "taxa_basica_mensal": taxa_mensal
    }


# ==========================================
# RENTABILIDADE MENSAL
# ==========================================

def calcular_rentabilidade_poupanca(
    selic_anual,
    tr_mensal
):

    validar_indicador(
        tr_mensal,
        "TR"
    )

    regra = identificar_regra_poupanca(
        selic_anual
    )

    taxa_basica = (
        regra["taxa_basica_mensal"] / 100
    )

    tr = tr_mensal / 100

    taxa_mensal = (
        (1 + taxa_basica)
        * (1 + tr)
        - 1
    ) * 100

    return taxa_mensal


# ==========================================
# RENTABILIDADE ANUAL EQUIVALENTE
# ==========================================

def calcular_rentabilidade_anual_poupanca(
    selic_anual,
    tr_mensal
):

    taxa_mensal = (
        calcular_rentabilidade_poupanca(
            selic_anual,
            tr_mensal
        )
    )

    return taxa_mensal_para_anual(
        taxa_mensal
    )


# ==========================================
# ANIVERSÁRIO DOS DEPÓSITOS
# ==========================================

def obter_data_base_aniversario(data_deposito):

    if type(data_deposito) is not date:

        raise ValueError(
            "Data de depósito inválida."
        )

    # Depósitos realizados nos dias 29, 30
    # e 31 possuem data-base no primeiro
    # dia do mês seguinte.

    if data_deposito.day >= 29:

        primeiro_dia = date(
            data_deposito.year,
            data_deposito.month,
            1
        )

        return adicionar_meses(
            primeiro_dia,
            1
        )

    return data_deposito


def calcular_aniversarios(
    data_deposito,
    data_resgate
):

    if type(data_resgate) is not date:

        raise ValueError(
            "Data de resgate inválida."
        )

    data_base = obter_data_base_aniversario(
        data_deposito
    )

    if data_resgate < data_deposito:

        raise ValueError(
            "O resgate não pode ocorrer "
            "antes do depósito."
        )

    if data_resgate < data_base:

        return 0

    meses = (
        (data_resgate.year - data_base.year) * 12
        + data_resgate.month
        - data_base.month
    )

    aniversario = adicionar_meses(
        data_base,
        meses
    )

    if aniversario > data_resgate:

        meses -= 1

    return max(0, meses)


# ==========================================
# RENDIMENTO INDIVIDUAL DO DEPÓSITO
# ==========================================

def calcular_rendimento_deposito(
    valor,
    taxa_mensal,
    data_deposito,
    data_resgate
):

    if not math.isfinite(valor) or valor < 0:

        raise ValueError(
            "Valor do depósito inválido."
        )

    validar_indicador(
        taxa_mensal,
        "Taxa mensal"
    )

    aniversarios = calcular_aniversarios(
        data_deposito,
        data_resgate
    )

    patrimonio = valor * (
        1 + taxa_mensal / 100
    ) ** aniversarios

    rendimento = patrimonio - valor

    return {
        "valor_aplicado": valor,
        "aniversarios": aniversarios,
        "patrimonio": patrimonio,
        "rendimento": rendimento
    }


# ==========================================
# SIMULAÇÃO DA POUPANÇA
# ==========================================

def simular_poupanca(
    capital,
    aporte,
    selic_anual,
    tr_mensal,
    meses,
    data_inicial=None
):

    validar_parametros(
        capital,
        aporte,
        meses
    )

    if data_inicial is None:

        data_inicial = date.today()

    if type(data_inicial) is not date:

        raise ValueError(
            "Data inicial inválida."
        )

    if data_inicial < DATA_NOVA_POUPANCA:

        raise ValueError(
            "O simulador contempla somente "
            "depósitos realizados a partir "
            "de 04/05/2012."
        )

    regra = identificar_regra_poupanca(
        selic_anual
    )

    taxa_mensal = (
        calcular_rentabilidade_poupanca(
            selic_anual,
            tr_mensal
        )
    )

    taxa_anual = taxa_mensal_para_anual(
        taxa_mensal
    )

    historico = []

    detalhamento_aportes = []

    depositos = []

    # ======================================
    # PREPARAÇÃO DOS DEPÓSITOS
    # ======================================

    for mes_deposito in range(meses + 1):

        valor = (
            capital
            if mes_deposito == 0
            else aporte
        )

        if valor == 0:

            continue

        data_deposito = adicionar_meses(
            data_inicial,
            mes_deposito
        )

        depositos.append({
            "mes": mes_deposito,
            "data": data_deposito,
            "valor": valor
        })

    # ======================================
    # EVOLUÇÃO MENSAL
    # ======================================

    for mes_atual in range(meses + 1):

        data_resgate = adicionar_meses(
            data_inicial,
            mes_atual
        )

        total_investido = 0.0

        patrimonio = 0.0

        for deposito in depositos:

            if deposito["mes"] > mes_atual:

                break

            resultado_deposito = (
                calcular_rendimento_deposito(
                    valor=deposito["valor"],
                    taxa_mensal=taxa_mensal,
                    data_deposito=deposito["data"],
                    data_resgate=data_resgate
                )
            )

            total_investido += deposito["valor"]

            patrimonio += resultado_deposito[
                "patrimonio"
            ]

            # Detalhamento no resgate final.

            if mes_atual == meses:

                data_base = (
                    obter_data_base_aniversario(
                        deposito["data"]
                    )
                )

                detalhamento_aportes.append({
                    "Data da aplicação": deposito["data"],
                    "Data do resgate": data_resgate,
                    "Data-base de aniversário": data_base,
                    "Dias aplicados": (
                        data_resgate - deposito["data"]
                    ).days,
                    "Aniversários completos": (
                        resultado_deposito["aniversarios"]
                    ),
                    "Valor aplicado": deposito["valor"],
                    "Rendimento bruto": (
                        resultado_deposito["rendimento"]
                    ),
                    "Regime IR": "isento",
                    "Alíquota IR (%)": 0.0,
                    "IR": 0.0,
                    "IOF": 0.0,
                    "Rendimento líquido": (
                        resultado_deposito["rendimento"]
                    ),
                    "Base legal": (
                        "Lei nº 8.177/1991 e "
                        "Lei nº 12.703/2012 — remuneração"
                    )
                })

        rendimento = (
            patrimonio - total_investido
        )

        historico.append({
            "Mês": mes_atual,
            "Data": data_resgate,
            "Total investido": total_investido,
            "Patrimônio": patrimonio,
            "Patrimônio bruto": patrimonio,
            "Patrimônio líquido": patrimonio,
            "Rendimentos": rendimento,
            "Rendimento bruto": rendimento,
            "Rendimento líquido": rendimento,
            "IR": 0.0,
            "IOF": 0.0,
            "Total de impostos": 0.0
        })

    # ======================================
    # CONSOLIDAÇÃO DOS RESULTADOS
    # ======================================

    resultado_final = historico[-1]

    return {
        "modalidade": "Poupança",

        "total_investido": resultado_final[
            "Total investido"
        ],

        "patrimonio_bruto": resultado_final[
            "Patrimônio bruto"
        ],

        "patrimonio_liquido": resultado_final[
            "Patrimônio líquido"
        ],

        "rendimento_bruto": resultado_final[
            "Rendimento bruto"
        ],

        "rendimento_liquido": resultado_final[
            "Rendimento líquido"
        ],

        "total_ir": 0.0,

        "total_iof": 0.0,

        "total_impostos": 0.0,

        "total_custos": 0.0,

        "selic_anual": selic_anual,

        "tr_mensal": tr_mensal,

        "taxa_anual": taxa_anual,

        "taxa_mensal": taxa_mensal,

        "taxa_basica_mensal": regra[
            "taxa_basica_mensal"
        ],

        "regra_remuneracao": regra[
            "descricao"
        ],

        "regime_remuneracao": regra[
            "regime"
        ],

        "regimes_tributarios": (
            ["isento"] if depositos else []
        ),

        "data_inicial": data_inicial,

        "data_resgate": resultado_final["Data"],

        "historico": historico,

        "detalhamento_aportes": detalhamento_aportes
    }
