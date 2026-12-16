from datetime import datetime
from zoneinfo import ZoneInfo

import streamlit as st

from src.indicadores import consultar_indicadores


@st.cache_data(ttl=3600, show_spinner=False)
def carregar_indicadores():
    indicadores = consultar_indicadores()

    atualizado_em = datetime.now(
        ZoneInfo("America/Sao_Paulo")
    )

    return indicadores, atualizado_em


def formatar_indicador(valor, casas=2):
    if valor is None:
        return "--"

    return f"{valor:.{casas}f}%".replace(".", ",")


def formatar_referencia(data, chave):
    if data is None:
        return "Indisponível"

    if chave == "ipca":
        return data.strftime("%m/%Y")

    return data.strftime("%d/%m/%Y")


def exibir_indicadores():

    esquerda, direita = st.columns([5, 1])

    with esquerda:
        st.subheader("Panorama econômico")

        st.caption(
            "Principais indicadores do mercado brasileiro."
        )

    with direita:
        if st.button(
            "Atualizar",
            icon=":material/refresh:",
            key="atualizar_mercado",
            width="stretch"
        ):
            carregar_indicadores.clear()

    with st.spinner("Consultando Banco Central..."):
        indicadores, atualizado_em = carregar_indicadores()

    configuracoes = {
        "cdi": {
            "titulo": "CDI",
            "descricao": "Taxa anualizada",
            "casas": 2
        },
        "selic": {
            "titulo": "Selic",
            "descricao": "Meta anual",
            "casas": 2
        },
        "ipca": {
            "titulo": "IPCA",
            "descricao": "Acumulado em 12 meses",
            "casas": 2
        },
        "tr": {
            "titulo": "TR",
            "descricao": "Taxa referencial mensal",
            "casas": 3
        }
    }

    colunas = st.columns(4)

    for coluna, chave in zip(
        colunas,
        configuracoes
    ):
        config = configuracoes[chave]
        indicador = indicadores[chave]

        valor = formatar_indicador(
            indicador["valor"],
            config["casas"]
        )

        referencia = formatar_referencia(
            indicador["data"],
            chave
        )

        with coluna:

            st.html(
                f"""
                <div class="tool-card">

                    <div style="
                        color: #A5B5A9;
                        font-size: 14px;
                        font-weight: 600;
                    ">
                        {config["titulo"]}
                    </div>

                    <div style="
                        color: #C5F36B;
                        font-size: 30px;
                        font-weight: 800;
                        margin: 12px 0;
                    ">
                        {valor}
                    </div>

                    <div class="tool-description">
                        {config["descricao"]}
                    </div>

                    <div style="
                        border-top: 1px solid #304331;
                        margin-top: 18px;
                        padding-top: 12px;
                        color: #819287;
                        font-size: 12px;
                    ">
                        Ref. {referencia}
                    </div>

                </div>
                """
            )

    indisponiveis = [
        configuracoes[chave]["titulo"]
        for chave, indicador in indicadores.items()
        if not indicador["disponivel"]
    ]

    if indisponiveis:
        st.warning(
            "Indicadores indisponíveis: "
            + ", ".join(indisponiveis)
        )

    st.caption(
        "Fonte: Banco Central do Brasil — SGS | "
        "Última consulta: "
        + atualizado_em.strftime("%d/%m/%Y às %H:%M")
    )

    st.caption(
        "Os indicadores representam dados observados "
        "e não garantem rentabilidade futura."
    )

    return indicadores