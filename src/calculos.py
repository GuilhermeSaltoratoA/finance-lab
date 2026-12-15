def juros_compostos(capital, taxa, meses, aporte=0):
    taxa_decimal = taxa / 100
    saldo = capital
    historico = []

    for mes in range(meses + 1):
        if mes > 0:
            saldo = saldo * (1 + taxa_decimal) + aporte

        total_investido = capital + aporte * mes

        historico.append({
            "Mês": mes,
            "Total investido": total_investido,
            "Patrimônio": saldo,
            "Rendimentos": saldo - total_investido
        })

    juros = saldo - (capital + aporte * meses)

    return saldo, juros, historico