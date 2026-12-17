
import math
from datetime import date


# ==========================================
# CONFIGURAÇÕES TRIBUTÁRIAS
# ==========================================

DATA_NOVO_REGIME = date(2027, 1, 1)

ALIQUOTA_NOVO_REGIME = 5.0

TITULOS_NOVO_REGIME = frozenset({
    "LCI",
    "LCA",
    "CRI",
    "CRA",
    "LIG"
})


# Decreto nº 6.306/2007
# Tabela regressiva do IOF

TABELA_IOF = (
    96, 93, 90, 86, 83,
    80, 76, 73, 70, 66,
    63, 60, 56, 53, 50,
    46, 43, 40, 36, 33,
    30, 26, 23, 20, 16,
    13, 10, 6, 3, 0
)


# ==========================================
# VALIDAÇÕES
# ==========================================

def validar_prazo(dias):

    if not isinstance(dias, int) or dias < 0:
        raise ValueError(
            "Prazo de aplicação inválido."
        )


def validar_data(data, nome):

    if type(data) is not date:
        raise ValueError(
            f"{nome} inválida."
        )


def validar_aliquota(aliquota):

    if (
        not math.isfinite(aliquota)
        or aliquota < 0
        or aliquota > 100
    ):
        raise ValueError(
            "Alíquota tributária inválida."
        )


# ==========================================
# IMPOSTO DE RENDA REGRESSIVO
# Lei nº 11.033/2004
# ==========================================

def aliquota_ir(dias):

    validar_prazo(dias)

    if dias <= 180:
        return 22.5

    if dias <= 360:
        return 20.0

    if dias <= 720:
        return 17.5

    return 15.0


# ==========================================
# IOF REGRESSIVO
# Decreto nº 6.306/2007
# ==========================================

def aliquota_iof(dias):

    validar_prazo(dias)

    if dias == 0:
        return 100.0

    if dias >= 30:
        return 0.0

    return float(
        TABELA_IOF[dias - 1]
    )


# ==========================================
# REGIME TRIBUTÁRIO DOS TÍTULOS
# Lei nº 15.588/2026
# Arts. 36, 38 e 40
# ==========================================

def identificar_regime_ir(
    modalidade,
    data_emissao=None,
    data_integralizacao=None
):

    modalidade = modalidade.strip().upper()

    # Poupança de pessoa física

    if modalidade in ["POUPANÇA", "POUPANCA"]:

        return {
            "regime": "isento",
            "aliquota_fixa": 0.0,
            "descricao": "Isenção de IR para pessoa física.",
            "base_legal": "Lei nº 8.981/1995"
        }

    # Títulos sujeitos à transição tributária

    if modalidade in TITULOS_NOVO_REGIME:

        validar_data(
            data_emissao,
            "Data de emissão"
        )

        validar_data(
            data_integralizacao,
            "Data de integralização"
        )

        if data_integralizacao < data_emissao:

            raise ValueError(
                "A integralização não pode ocorrer "
                "antes da emissão do título."
            )

        regime_anterior = (
            data_emissao < DATA_NOVO_REGIME
            and data_integralizacao < DATA_NOVO_REGIME
        )

        if regime_anterior:

            return {
                "regime": "isento",
                "aliquota_fixa": 0.0,
                "descricao": (
                    "Isenção preservada para título "
                    "emitido e integralizado até "
                    "31/12/2026."
                ),
                "base_legal": (
                    "Lei nº 15.588/2026, art. 38"
                )
            }

        return {
            "regime": "fixo",
            "aliquota_fixa": ALIQUOTA_NOVO_REGIME,
            "descricao": (
                "IR de 5% sobre os rendimentos, "
                "conforme o regime aplicável "
                "a partir de 2027."
            ),
            "base_legal": (
                "Lei nº 15.588/2026, arts. 36 e 40"
            )
        }

    # Investimentos sujeitos à tabela regressiva

    modalidades_regressivas = {
        "CDB",
        "CDB PÓS-FIXADO",
        "CDB PREFIXADO",
        "CDB IPCA+",
        "TESOURO DIRETO",
        "TESOURO SELIC",
        "TESOURO PREFIXADO",
        "TESOURO IPCA+"
    }

    if modalidade in modalidades_regressivas:

        return {
            "regime": "regressivo",
            "aliquota_fixa": None,
            "descricao": (
                "Imposto de Renda conforme "
                "o prazo da aplicação."
            ),
            "base_legal": (
                "Lei nº 11.033/2004, art. 1º"
            )
        }

    raise ValueError(
        "Modalidade sem regime tributário definido."
    )


# ==========================================
# CÁLCULO DA TRIBUTAÇÃO
# ==========================================

def calcular_tributacao(
    rendimento_bruto,
    dias,
    isento_ir=False,
    isento_iof=False,
    aliquota_ir_fixa=None
):

    validar_prazo(dias)

    if not math.isfinite(rendimento_bruto):

        raise ValueError(
            "Rendimento inválido."
        )

    if aliquota_ir_fixa is not None:

        validar_aliquota(
            aliquota_ir_fixa
        )

    if (
        isento_ir
        and aliquota_ir_fixa not in (None, 0)
    ):

        raise ValueError(
            "Não é possível combinar isenção "
            "com uma alíquota positiva de IR."
        )

    base_tributavel = max(
        0,
        rendimento_bruto
    )

    # IOF

    taxa_iof = (
        0.0
        if isento_iof
        else aliquota_iof(dias)
    )

    valor_iof = (
        base_tributavel
        * taxa_iof
        / 100
    )

    # Base de cálculo do IR

    base_ir = (
        base_tributavel
        - valor_iof
    )

    # Identificação da alíquota de IR

    if isento_ir:

        taxa_ir = 0.0

        regime_ir = "isento"

    elif aliquota_ir_fixa is not None:

        taxa_ir = float(
            aliquota_ir_fixa
        )

        regime_ir = (
            "isento"
            if taxa_ir == 0
            else "fixo"
        )

    else:

        taxa_ir = aliquota_ir(dias)

        regime_ir = "regressivo"

    # Imposto de Renda

    valor_ir = (
        base_ir
        * taxa_ir
        / 100
    )

    # Resultado líquido

    total_impostos = (
        valor_iof
        + valor_ir
    )

    rendimento_liquido = (
        rendimento_bruto
        - total_impostos
    )

    return {
        "rendimento_bruto": rendimento_bruto,
        "aliquota_iof": taxa_iof,
        "valor_iof": valor_iof,
        "aliquota_ir": taxa_ir,
        "valor_ir": valor_ir,
        "total_impostos": total_impostos,
        "rendimento_liquido": rendimento_liquido,
        "regime_ir": regime_ir,
        "base_ir": base_ir
    }
