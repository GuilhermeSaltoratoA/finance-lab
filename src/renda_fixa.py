import math
from calendar import monthrange
from datetime import date

from src.tributacao import (
    calcular_tributacao,
    identificar_regime_ir
)


# ==========================================
# VALIDAÇÃO DOS PARÂMETROS
# ==========================================

def validar_taxa(taxa):

    if not math.isfinite(taxa) or taxa <= -100:
        raise ValueError("Taxa inválida.")


def validar_parametros(capital, aporte, meses):

    if not math.isfinite(capital) or capital < 0:
        raise ValueError("Capital inicial inválido.")

    if not math.isfinite(aporte) or aporte < 0:
        raise ValueError("Aporte mensal inválido.")

    if not isinstance(meses, int) or meses < 1:
        raise ValueError("Prazo inválido.")


# ==========================================
# CONVERSÃO DE TAXAS
# ==========================================

def taxa_anual_para_mensal(taxa_anual):

    validar_taxa(taxa_anual)

    return (
        (1 + taxa_anual / 100) ** (1 / 12) - 1
    ) * 100


def taxa_mensal_para_anual(taxa_mensal):

    validar_taxa(taxa_mensal)

    return (
        (1 + taxa_mensal / 100) ** 12 - 1
    ) * 100


# ==========================================
# RENTABILIDADE PREFIXADA
# ==========================================

def calcular_prefixado(taxa_anual):

    validar_taxa(taxa_anual)

    return taxa_anual


# ==========================================
# RENTABILIDADE PÓS-FIXADA
# ==========================================

def calcular_pos_fixado(cdi_anual, percentual_cdi):

    validar_taxa(cdi_anual)

    if (
        not math.isfinite(percentual_cdi)
        or percentual_cdi < 0
    ):
        raise ValueError(
            "Percentual do CDI inválido."
        )

    cdi_diario = (
        (1 + cdi_anual / 100) ** (1 / 252) - 1
    )

    rendimento_diario = (
        cdi_diario * percentual_cdi / 100
    )

    if rendimento_diario <= -1:
        raise ValueError(
            "Rendimento diário inválido."
        )

    return (
        (1 + rendimento_diario) ** 252 - 1
    ) * 100


# ==========================================
# RENTABILIDADE HÍBRIDA
# ==========================================

def calcular_hibrido(ipca_anual, taxa_real):

    validar_taxa(ipca_anual)
    validar_taxa(taxa_real)

    return (
        (1 + ipca_anual / 100)
        * (1 + taxa_real / 100)
        - 1
    ) * 100


# ==========================================
# MANIPULAÇÃO DE DATAS
# ==========================================

def adicionar_meses(data_inicial, meses):

    mes = data_inicial.month - 1 + meses

    ano = data_inicial.year + mes // 12
    mes = mes % 12 + 1

    ultimo_dia = monthrange(ano, mes)[1]

    dia = min(
        data_inicial.day,
        ultimo_dia
    )

    return date(ano, mes, dia)


# ==========================================
# REGIME TRIBUTÁRIO POR APORTE
# ==========================================

def obter_regime_aporte(
    modalidade,
    data_aporte,
    isento_ir=False,
    aliquota_ir_fixa=None,
    data_emissao=None,
    data_integralizacao=None
):

    # Simulações manuais e compatibilidade
    # com versões anteriores.

    if modalidade is None or modalidade == "Personalizado":

        return {
            "isento_ir": isento_ir,
            "aliquota_ir_fixa": aliquota_ir_fixa,
            "base_legal": "Premissa personalizada"
        }

    # Quando as datas não são informadas,
    # considera um título novo emitido e
    # integralizado na data da aplicação.

    emissao = (
        data_emissao
        if data_emissao is not None
        else data_aporte
    )

    integralizacao = (
        data_integralizacao
        if data_integralizacao is not None
        else data_aporte
    )

    if emissao > data_aporte:
        raise ValueError(
            "A emissão não pode ocorrer "
            "após a aplicação."
        )

    if integralizacao > data_aporte:
        raise ValueError(
            "A integralização não pode ocorrer "
            "após a aplicação."
        )

    regime = identificar_regime_ir(
        modalidade=modalidade,
        data_emissao=emissao,
        data_integralizacao=integralizacao
    )

    return {
        "isento_ir": regime["regime"] == "isento",
        "aliquota_ir_fixa": regime["aliquota_fixa"],
        "base_legal": regime["base_legal"]
    }


# ==========================================
# SIMULAÇÃO DE RENDA FIXA
# ==========================================

def simular_renda_fixa(
    capital,
    aporte,
    taxa_anual,
    meses,
    data_inicial=None,
    isento_ir=False,
    isento_iof=False,
    modalidade=None,
    aliquota_ir_fixa=None,
    data_emissao=None,
    data_integralizacao=None
):

    validar_parametros(
        capital,
        aporte,
        meses
    )

    validar_taxa(taxa_anual)

    if data_inicial is None:
        data_inicial = date.today()

    if type(data_inicial) is not date:
        raise ValueError(
            "Data inicial inválida."
        )

    if (
        data_emissao is not None
        and type(data_emissao) is not date
    ):
        raise ValueError(
            "Data de emissão inválida."
        )

    if (
        data_integralizacao is not None
        and type(data_integralizacao) is not date
    ):
        raise ValueError(
            "Data de integralização inválida."
        )

    if (
        (data_emissao is None)
        != (data_integralizacao is None)
    ):
        raise ValueError(
            "Informe conjuntamente as datas "
            "de emissão e integralização."
        )

    taxa_mensal = (
        taxa_anual_para_mensal(taxa_anual) / 100
    )

    historico = []
    detalhamento_aportes = []

    # ======================================
    # PREPARAÇÃO INDIVIDUAL DOS APORTES
    # ======================================

    aplicacoes = []

    for mes_aporte in range(meses + 1):

        valor_aplicado = (
            capital if mes_aporte == 0 else aporte
        )

        if valor_aplicado == 0:
            continue

        data_aporte = adicionar_meses(
            data_inicial,
            mes_aporte
        )

        # Datas específicas são utilizadas
        # somente para a aplicação inicial.
        #
        # Aportes futuros são considerados
        # novas aplicações em novos títulos.

        emissao_aporte = (
            data_emissao
            if mes_aporte == 0
            else None
        )

        integralizacao_aporte = (
            data_integralizacao
            if mes_aporte == 0
            else None
        )

        regime = obter_regime_aporte(
            modalidade=modalidade,
            data_aporte=data_aporte,
            isento_ir=isento_ir,
            aliquota_ir_fixa=aliquota_ir_fixa,
            data_emissao=emissao_aporte,
            data_integralizacao=integralizacao_aporte
        )

        aplicacoes.append({
            "mes": mes_aporte,
            "data": data_aporte,
            "valor": valor_aplicado,
            "regime": regime
        })

    # ======================================
    # EVOLUÇÃO MENSAL DO PATRIMÔNIO
    # ======================================

    for mes_atual in range(meses + 1):

        data_resgate = adicionar_meses(
            data_inicial,
            mes_atual
        )

        total_investido = 0.0
        patrimonio_bruto = 0.0
        total_ir = 0.0
        total_iof = 0.0

        for aplicacao in aplicacoes:

            mes_aporte = aplicacao["mes"]

            if mes_aporte > mes_atual:
                break

            valor_aplicado = aplicacao["valor"]
            data_aporte = aplicacao["data"]
            regime = aplicacao["regime"]

            meses_aplicados = (
                mes_atual - mes_aporte
            )

            dias_aplicados = (
                data_resgate - data_aporte
            ).days

            valor_bruto = valor_aplicado * (
                1 + taxa_mensal
            ) ** meses_aplicados

            rendimento_bruto = (
                valor_bruto - valor_aplicado
            )

            # Tributação individual da aplicação

            impostos = calcular_tributacao(
                rendimento_bruto=rendimento_bruto,
                dias=dias_aplicados,
                isento_ir=regime["isento_ir"],
                isento_iof=isento_iof,
                aliquota_ir_fixa=regime[
                    "aliquota_ir_fixa"
                ]
            )

            total_investido += valor_aplicado

            patrimonio_bruto += valor_bruto

            total_ir += impostos["valor_ir"]

            total_iof += impostos["valor_iof"]

            # Detalhamento no resgate final

            if mes_atual == meses:

                detalhamento_aportes.append({
                    "Data da aplicação": data_aporte,
                    "Data do resgate": data_resgate,
                    "Dias aplicados": dias_aplicados,
                    "Valor aplicado": valor_aplicado,
                    "Rendimento bruto": rendimento_bruto,
                    "Regime IR": impostos["regime_ir"],
                    "Alíquota IR (%)": impostos[
                        "aliquota_ir"
                    ],
                    "IR": impostos["valor_ir"],
                    "IOF": impostos["valor_iof"],
                    "Rendimento líquido": impostos[
                        "rendimento_liquido"
                    ],
                    "Base legal": regime["base_legal"]
                })

        # Consolidação mensal

        total_impostos = total_ir + total_iof

        patrimonio_liquido = (
            patrimonio_bruto - total_impostos
        )

        rendimento_bruto = (
            patrimonio_bruto - total_investido
        )

        rendimento_liquido = (
            patrimonio_liquido - total_investido
        )

        historico.append({
            "Mês": mes_atual,
            "Data": data_resgate,
            "Total investido": total_investido,
            "Patrimônio": patrimonio_bruto,
            "Patrimônio bruto": patrimonio_bruto,
            "Patrimônio líquido": patrimonio_liquido,
            "Rendimentos": rendimento_bruto,
            "Rendimento bruto": rendimento_bruto,
            "Rendimento líquido": rendimento_liquido,
            "IR": total_ir,
            "IOF": total_iof,
            "Total de impostos": total_impostos
        })

    # ======================================
    # RESULTADO FINAL
    # ======================================

    resultado_final = historico[-1]

    regimes_utilizados = sorted({
        aplicacao["Regime IR"]
        for aplicacao in detalhamento_aportes
    })

    return {
        "modalidade": modalidade,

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

        "total_ir": resultado_final["IR"],

        "total_iof": resultado_final["IOF"],

        "total_impostos": resultado_final[
            "Total de impostos"
        ],

        "taxa_anual": taxa_anual,

        "taxa_mensal": taxa_mensal * 100,

        "data_inicial": data_inicial,

        "data_resgate": resultado_final["Data"],

        "regimes_tributarios": regimes_utilizados,

        "historico": historico,

        "detalhamento_aportes": detalhamento_aportes
    }