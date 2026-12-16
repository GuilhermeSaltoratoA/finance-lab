import math


# Validação das taxas
def validar_taxa(taxa):
    if not math.isfinite(taxa) or taxa <= -100:
        raise ValueError("Taxa inválida.")


# Conversão de taxa anual para mensal
def taxa_anual_para_mensal(taxa_anual):
    validar_taxa(taxa_anual)

    return (
        (1 + taxa_anual / 100) ** (1 / 12) - 1
    ) * 100


# Conversão de taxa mensal para anual
def taxa_mensal_para_anual(taxa_mensal):
    validar_taxa(taxa_mensal)

    return (
        (1 + taxa_mensal / 100) ** 12 - 1
    ) * 100


# Rentabilidade prefixada
def calcular_prefixado(taxa_anual):
    validar_taxa(taxa_anual)

    return taxa_anual


# Rentabilidade pós-fixada
def calcular_pos_fixado(cdi_anual, percentual_cdi):
    validar_taxa(cdi_anual)

    if not math.isfinite(percentual_cdi) or percentual_cdi < 0:
        raise ValueError("Percentual do CDI inválido.")

    cdi_diario = (
        (1 + cdi_anual / 100) ** (1 / 252) - 1
    )

    rendimento_diario = (
        cdi_diario * percentual_cdi / 100
    )

    if rendimento_diario <= -1:
        raise ValueError("Rendimento diário inválido.")

    rendimento_anual = (
        (1 + rendimento_diario) ** 252 - 1
    )

    return rendimento_anual * 100


# Rentabilidade híbrida: IPCA + taxa real
def calcular_hibrido(ipca_anual, taxa_real):
    validar_taxa(ipca_anual)
    validar_taxa(taxa_real)

    rendimento_anual = (
        (1 + ipca_anual / 100)
        * (1 + taxa_real / 100)
        - 1
    )

    return rendimento_anual * 100


# Simulação de investimento bruto
def simular_renda_fixa(
    capital,
    aporte,
    taxa_anual,
    meses
):
    if not math.isfinite(capital) or capital < 0:
        raise ValueError("Capital inicial inválido.")

    if not math.isfinite(aporte) or aporte < 0:
        raise ValueError("Aporte mensal inválido.")

    if not isinstance(meses, int) or meses < 1:
        raise ValueError("Prazo inválido.")

    taxa_mensal = (
        taxa_anual_para_mensal(taxa_anual) / 100
    )

    saldo = capital
    historico = []

    for mes in range(meses + 1):

        if mes > 0:
            saldo = saldo * (1 + taxa_mensal)
            saldo += aporte

        total_investido = capital + aporte * mes

        rendimento = saldo - total_investido

        historico.append({
            "Mês": mes,
            "Total investido": total_investido,
            "Patrimônio": saldo,
            "Rendimentos": rendimento
        })

    total_investido = capital + aporte * meses

    rendimento_bruto = saldo - total_investido

    return {
        "total_investido": total_investido,
        "patrimonio_bruto": saldo,
        "rendimento_bruto": rendimento_bruto,
        "taxa_anual": taxa_anual,
        "taxa_mensal": taxa_mensal * 100,
        "historico": historico
    }