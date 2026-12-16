import math
from datetime import date, datetime, timedelta

import requests


URL_BASE = (
    "https://api.bcb.gov.br/dados/serie/"
    "bcdata.sgs.{codigo}/dados"
)


def consultar_serie(codigo, quantidade=1):
    hoje = date.today()

    periodo = max(90, quantidade * 35 + 90)

    data_inicial = hoje - timedelta(days=periodo)

    url = URL_BASE.format(codigo=codigo)

    resposta = requests.get(
        url,
        params={
            "formato": "json",
            "dataInicial": data_inicial.strftime("%d/%m/%Y"),
            "dataFinal": hoje.strftime("%d/%m/%Y")
        },
        timeout=15
    )

    resposta.raise_for_status()

    dados = resposta.json()

    if not isinstance(dados, list) or not dados:
        raise ValueError(
            f"Nenhum dado encontrado para a série {codigo}."
        )

    registros = []

    for item in dados:
        data_referencia = datetime.strptime(
            item["data"],
            "%d/%m/%Y"
        ).date()

        # Ignorar registros com datas futuras
        if data_referencia > hoje:
            continue

        valor = float(
            str(item["valor"]).replace(",", ".")
        )

        if not math.isfinite(valor):
            raise ValueError("Indicador inválido.")

        registros.append({
            "data": data_referencia,
            "valor": valor
        })

    registros.sort(
        key=lambda item: item["data"]
    )

    if len(registros) < quantidade:
        raise ValueError(
            f"Histórico insuficiente para a série {codigo}."
        )

    return registros[-quantidade:]


def consultar_cdi():
    registro = consultar_serie(4389)[-1]

    return {
        "nome": "CDI",
        "valor": registro["valor"],
        "data": registro["data"],
        "unidade": "% a.a."
    }


def consultar_selic():
    registro = consultar_serie(432)[-1]

    return {
        "nome": "Meta Selic",
        "valor": registro["valor"],
        "data": registro["data"],
        "unidade": "% a.a."
    }


def consultar_ipca():
    registros = consultar_serie(433, 12)

    meses = [
        item["data"].year * 12 + item["data"].month
        for item in registros
    ]

    if any(
        atual - anterior != 1
        for anterior, atual in zip(meses, meses[1:])
    ):
        raise ValueError(
            "Histórico mensal incompleto."
        )

    acumulado = 1.0

    for registro in registros:
        acumulado *= (
            1 + registro["valor"] / 100
        )

    return {
        "nome": "IPCA",
        "valor": (acumulado - 1) * 100,
        "data": registros[-1]["data"],
        "unidade": "% em 12 meses"
    }


def consultar_tr():
    registro = consultar_serie(226)[-1]

    return {
        "nome": "TR",
        "valor": registro["valor"],
        "data": registro["data"],
        "unidade": "% a.m."
    }


def consultar_indicadores():
    consultas = {
        "cdi": consultar_cdi,
        "selic": consultar_selic,
        "ipca": consultar_ipca,
        "tr": consultar_tr
    }

    indicadores = {}

    for chave, consulta in consultas.items():

        try:
            indicadores[chave] = {
                **consulta(),
                "disponivel": True,
                "erro": None
            }

        except (
            requests.RequestException,
            ValueError,
            TypeError,
            KeyError
        ) as erro:

            indicadores[chave] = {
                "nome": chave.upper(),
                "valor": None,
                "data": None,
                "unidade": None,
                "disponivel": False,
                "erro": str(erro)
            }

    return indicadores