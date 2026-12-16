import math


# Tabela regressiva do IOF
TABELA_IOF = (
    96, 93, 90, 86, 83,
    80, 76, 73, 70, 66,
    63, 60, 56, 53, 50,
    46, 43, 40, 36, 33,
    30, 26, 23, 20, 16,
    13, 10, 6, 3, 0
)


def validar_prazo(dias):
    if not isinstance(dias, int) or dias < 0:
        raise ValueError("Prazo de aplicação inválido.")


def aliquota_ir(dias):
    validar_prazo(dias)

    if dias <= 180:
        return 22.5

    if dias <= 360:
        return 20.0

    if dias <= 720:
        return 17.5

    return 15.0


def aliquota_iof(dias):
    validar_prazo(dias)

    if dias == 0:
        return 100.0

    if dias >= 30:
        return 0.0

    return float(TABELA_IOF[dias - 1])


def calcular_tributacao(
    rendimento_bruto,
    dias,
    isento_ir=False,
    isento_iof=False
):
    validar_prazo(dias)

    if not math.isfinite(rendimento_bruto):
        raise ValueError("Rendimento inválido.")

    base_tributavel = max(0, rendimento_bruto)

    taxa_iof = (
        0.0 if isento_iof else aliquota_iof(dias)
    )

    valor_iof = (
        base_tributavel * taxa_iof / 100
    )

    base_ir = base_tributavel - valor_iof

    taxa_ir = (
        0.0 if isento_ir else aliquota_ir(dias)
    )

    valor_ir = base_ir * taxa_ir / 100

    total_impostos = valor_iof + valor_ir

    rendimento_liquido = (
        rendimento_bruto - total_impostos
    )

    return {
        "rendimento_bruto": rendimento_bruto,
        "aliquota_iof": taxa_iof,
        "valor_iof": valor_iof,
        "aliquota_ir": taxa_ir,
        "valor_ir": valor_ir,
        "total_impostos": total_impostos,
        "rendimento_liquido": rendimento_liquido
    }