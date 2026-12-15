def juros_compostos(capital, taxa, meses):
    taxa_decimal = taxa / 100

    montante = capital * (1 + taxa_decimal) ** meses

    juros = montante - capital

    return montante, juros