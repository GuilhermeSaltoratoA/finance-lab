import math
from datetime import datetime

import requests


URL_BASE = (
    "https://api.bcb.gov.br/dados/serie/"
    "bcdata.sgs.{codigo}/dados/ultimos/{quantidade}"
)


def consultar_serie(codigo, quantidade=1):
    url = URL_BASE.format(
        codigo=codigo,
        quantidade=quantidade
    )

    resposta = requests.get(
        url,
        params={"formato": "json"},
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
        valor = float(
            str(item["valor"]).replace(",", ".")
        )

        if not math.isfinite(valor):
            raise ValueError("Indicador inválido.")

        registros.append({
            "data": datetime.strptime(
                item["data"],
                "%d/%m/%Y"
            ).date(),
            "valor": valor
        })

    return sorted(
        registros,
        key=lambda item: item["data"]
    )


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

    if len(registros) != 12:
        raise ValueError(
            "Histórico insuficiente para calcular o IPCA."
        )

    meses = [
        item["data"].year * 12 + item["data"].month
        for item in registros
    ]

    if any(
        atual - anterior != 1
        for anterior, atual in zip(meses, meses[1:])
    ):
        raise ValueError("Histórico mensal incompleto.")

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