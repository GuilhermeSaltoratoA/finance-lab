
import math

from datetime import date

from src.renda_fixa import (
    validar_parametros,
    calcular_prefixado,
    calcular_pos_fixado,
    calcular_hibrido,
    simular_renda_fixa
)

from src.tesouro_direto import (
    MODALIDADES_TESOURO,
    TAXA_CUSTODIA_B3,
    calcular_tesouro_selic,
    calcular_tesouro_prefixado,
    calcular_tesouro_ipca,
    simular_tesouro_direto
)

from src.poupanca import (
    simular_poupanca
)


# ==========================================
# MODALIDADES DISPONÍVEIS
# ==========================================

MODALIDADES_COMPARADOR = (
    "CDB pós-fixado",
    "CDB prefixado",
    "CDB IPCA+",
    "LCI",
    "LCA",
    "Tesouro Selic",
    "Tesouro Prefixado",
    "Tesouro IPCA+",
    "Poupança",
    "Personalizado"
)

MINIMO_INVESTIMENTOS = 2

MAXIMO_INVESTIMENTOS = 10


# ==========================================
# VALIDAÇÃO DOS INVESTIMENTOS
# ==========================================

def validar_investimentos(investimentos):

    if not isinstance(investimentos, (list, tuple)):

        raise ValueError(
            "Informe uma lista de investimentos."
        )

    if not (
        MINIMO_INVESTIMENTOS
        <= len(investimentos)
        <= MAXIMO_INVESTIMENTOS
    ):

        raise ValueError(
            "Selecione entre 2 e 10 investimentos."
        )

    nomes = set()

    for investimento in investimentos:

        if not isinstance(investimento, dict):

            raise ValueError(
                "Configuração de investimento inválida."
            )

        modalidade = investimento.get("modalidade")

        if modalidade not in MODALIDADES_COMPARADOR:

            raise ValueError(
                f"Modalidade inválida: {modalidade}"
            )

        nome = investimento.get(
            "nome",
            modalidade
        )

        if not isinstance(nome, str) or not nome.strip():

            raise ValueError(
                "Nome do investimento inválido."
            )

        nome = nome.strip().casefold()

        if nome in nomes:

            raise ValueError(
                "Os investimentos devem possuir "
                "nomes diferentes."
            )

        nomes.add(nome)


# ==========================================
# LEITURA DOS PARÂMETROS
# ==========================================

def obter_parametro(investimento, chave):

    if chave not in investimento:

        raise ValueError(
            f"Parâmetro obrigatório: {chave}"
        )

    valor = investimento[chave]

    if (
        isinstance(valor, bool)
        or not isinstance(valor, (int, float))
        or not math.isfinite(valor)
    ):

        raise ValueError(
            f"Parâmetro inválido: {chave}"
        )

    return valor


# ==========================================
# RENTABILIDADE POR MODALIDADE
# ==========================================

def calcular_taxa_investimento(investimento):

    modalidade = investimento["modalidade"]

    # CDB, LCI e LCA vinculados ao CDI.

    if modalidade in (
        "CDB pós-fixado",
        "LCI",
        "LCA"
    ):

        return calcular_pos_fixado(
            cdi_anual=obter_parametro(
                investimento,
                "cdi_anual"
            ),
            percentual_cdi=obter_parametro(
                investimento,
                "percentual_cdi"
            )
        )

    # CDB IPCA+

    if modalidade == "CDB IPCA+":

        return calcular_hibrido(
            ipca_anual=obter_parametro(
                investimento,
                "ipca_anual"
            ),
            taxa_real=obter_parametro(
                investimento,
                "taxa_real"
            )
        )

    # Tesouro Selic

    if modalidade == "Tesouro Selic":

        return calcular_tesouro_selic(
            selic_anual=obter_parametro(
                investimento,
                "selic_anual"
            ),
            taxa_adicional=investimento.get(
                "taxa_adicional",
                0.0
            )
        )

    # Tesouro IPCA+

    if modalidade == "Tesouro IPCA+":

        return calcular_tesouro_ipca(
            ipca_anual=obter_parametro(
                investimento,
                "ipca_anual"
            ),
            taxa_real=obter_parametro(
                investimento,
                "taxa_real"
            )
        )

    # Tesouro Prefixado

    if modalidade == "Tesouro Prefixado":

        return calcular_tesouro_prefixado(
            obter_parametro(
                investimento,
                "taxa_anual"
            )
        )

    # CDB prefixado e personalizado.

    if modalidade in (
        "CDB prefixado",
        "Personalizado"
    ):

        return calcular_prefixado(
            obter_parametro(
                investimento,
                "taxa_anual"
            )
        )

    raise ValueError(
        "Modalidade sem cálculo de taxa definido."
    )


# ==========================================
# SIMULAÇÃO INDIVIDUAL
# ==========================================

def simular_investimento(
    investimento,
    capital,
    aporte,
    meses,
    data_inicial
):

    modalidade = investimento["modalidade"]

    nome = investimento.get(
        "nome",
        modalidade
    ).strip()

    # Parâmetros compartilhados.

    parametros = {
        "capital": capital,
        "aporte": aporte,
        "meses": meses,
        "data_inicial": data_inicial
    }

    # ======================================
    # POUPANÇA
    # ======================================

    if modalidade == "Poupança":

        resultado = simular_poupanca(
            **parametros,
            selic_anual=obter_parametro(
                investimento,
                "selic_anual"
            ),
            tr_mensal=obter_parametro(
                investimento,
                "tr_mensal"
            )
        )

    # ======================================
    # TESOURO DIRETO
    # ======================================

    elif modalidade in MODALIDADES_TESOURO:

        taxa_anual = calcular_taxa_investimento(
            investimento
        )

        resultado = simular_tesouro_direto(
            **parametros,
            modalidade=modalidade,
            taxa_anual=taxa_anual,
            taxa_custodia=investimento.get(
                "taxa_custodia",
                TAXA_CUSTODIA_B3
            ),
            taxa_administrativa=investimento.get(
                "taxa_administrativa",
                0.0
            ),
            saldo_selic_externo=investimento.get(
                "saldo_selic_externo",
                0.0
            )
        )

    # ======================================
    # CDB, LCI, LCA E PERSONALIZADO
    # ======================================

    else:

        taxa_anual = calcular_taxa_investimento(
            investimento
        )

        configuracao = {
            "modalidade": modalidade,
            "isento_ir": False,
            "isento_iof": False,
            "aliquota_ir_fixa": None
        }

        # LCI e LCA:
        # Cenário tributário experimental.
        # Não representa validação legal.

        if modalidade in ("LCI", "LCA"):

            configuracao["isento_iof"] = True

            configuracao["data_emissao"] = (
                investimento.get("data_emissao")
            )

            configuracao["data_integralizacao"] = (
                investimento.get(
                    "data_integralizacao"
                )
            )

        # Tributação personalizada.

        if modalidade == "Personalizado":

            configuracao["isento_ir"] = (
                investimento.get(
                    "isento_ir",
                    False
                )
            )

            configuracao["isento_iof"] = (
                investimento.get(
                    "isento_iof",
                    False
                )
            )

            configuracao["aliquota_ir_fixa"] = (
                investimento.get(
                    "aliquota_ir_fixa"
                )
            )

        resultado = simular_renda_fixa(
            **parametros,
            taxa_anual=taxa_anual,
            **configuracao
        )

    # ======================================
    # NORMALIZAÇÃO DOS RESULTADOS
    # ======================================

    resultado["nome"] = nome

    resultado["modalidade"] = modalidade

    resultado["total_custos"] = resultado.get(
        "total_custos",
        0.0
    )

    resultado["total_custodia"] = resultado.get(
        "total_custodia",
        0.0
    )

    resultado["total_administracao"] = resultado.get(
        "total_administracao",
        0.0
    )

    resultado["total_descontos"] = (
        resultado["total_impostos"]
        + resultado["total_custos"]
    )

    total_investido = resultado["total_investido"]

    resultado["retorno_sobre_capital_investido"] = (
        resultado["rendimento_liquido"]
        / total_investido
        * 100
        if total_investido > 0
        else 0.0
    )

    resultado["tributacao_experimental"] = (
        modalidade in ("LCI", "LCA")
    )

    return resultado


# ==========================================
# CLASSIFICAÇÃO DOS INVESTIMENTOS
# ==========================================

def classificar_investimentos(resultados):

    ordenados = sorted(
        resultados,
        key=lambda item: (
            -item["patrimonio_liquido"],
            item["nome"].casefold()
        )
    )

    if not ordenados:

        return []

    maior_patrimonio = ordenados[0][
        "patrimonio_liquido"
    ]

    classificacao = []

    patrimonio_anterior = None

    posicao = 0

    for indice, resultado in enumerate(
        ordenados,
        start=1
    ):

        patrimonio = resultado[
            "patrimonio_liquido"
        ]

        # Empates considerados com precisão
        # de centavos.

        patrimonio_centavos = round(
            patrimonio,
            2
        )

        if patrimonio_centavos != patrimonio_anterior:

            posicao = indice

        patrimonio_anterior = patrimonio_centavos

        classificacao.append({
            "posicao": posicao,

            "nome": resultado["nome"],

            "modalidade": resultado["modalidade"],

            "taxa_anual": resultado["taxa_anual"],

            "total_investido": resultado[
                "total_investido"
            ],

            "patrimonio_bruto": resultado[
                "patrimonio_bruto"
            ],

            "patrimonio_liquido": patrimonio,

            "rendimento_bruto": resultado[
                "rendimento_bruto"
            ],

            "rendimento_liquido": resultado[
                "rendimento_liquido"
            ],

            "total_ir": resultado["total_ir"],

            "total_iof": resultado["total_iof"],

            "total_impostos": resultado[
                "total_impostos"
            ],

            "total_custos": resultado[
                "total_custos"
            ],

            "total_descontos": resultado[
                "total_descontos"
            ],

            "retorno_sobre_capital_investido": (
                resultado[
                    "retorno_sobre_capital_investido"
                ]
            ),

            "diferenca_para_maior_resultado": max(
                0.0,
                maior_patrimonio - patrimonio
            ),

            "tributacao_experimental": resultado[
                "tributacao_experimental"
            ]
        })

    return classificacao


# ==========================================
# HISTÓRICO COMPARATIVO
# ==========================================

def consolidar_historicos(resultados):

    historico = []

    for resultado in resultados:

        for registro in resultado["historico"]:

            historico.append({
                "Investimento": resultado["nome"],

                "Modalidade": resultado["modalidade"],

                "Mês": registro["Mês"],

                "Data": registro["Data"],

                "Total investido": registro[
                    "Total investido"
                ],

                "Patrimônio bruto": registro[
                    "Patrimônio bruto"
                ],

                "Patrimônio líquido": registro[
                    "Patrimônio líquido"
                ],

                "Rendimento líquido": registro[
                    "Rendimento líquido"
                ],

                "IR": registro["IR"],

                "IOF": registro["IOF"],

                "Total de custos": registro.get(
                    "Total de custos",
                    0.0
                )
            })

    return historico


# ==========================================
# COMPARADOR PRINCIPAL
# ==========================================

def comparar_investimentos(
    investimentos,
    capital,
    aporte,
    meses,
    data_inicial=None
):

    validar_parametros(
        capital,
        aporte,
        meses
    )

    validar_investimentos(
        investimentos
    )

    if data_inicial is None:

        data_inicial = date.today()

    if type(data_inicial) is not date:

        raise ValueError(
            "Data inicial inválida."
        )

    resultados = []

    # Cada investimento utiliza o mesmo
    # capital, aporte, prazo e data inicial.

    for investimento in investimentos:

        resultado = simular_investimento(
            investimento=investimento,
            capital=capital,
            aporte=aporte,
            meses=meses,
            data_inicial=data_inicial
        )

        resultados.append(resultado)

    # ======================================
    # CLASSIFICAÇÃO
    # ======================================

    classificacao = classificar_investimentos(
        resultados
    )

    maior_resultado = classificacao[0]

    menor_resultado = classificacao[-1]

    diferenca = (
        maior_resultado["patrimonio_liquido"]
        - menor_resultado["patrimonio_liquido"]
    )

    lideres = [
        item["nome"]
        for item in classificacao
        if item["posicao"] == 1
    ]

    # ======================================
    # HISTÓRICO CONSOLIDADO
    # ======================================

    historico = consolidar_historicos(
        resultados
    )

    possui_tributacao_experimental = any(
        resultado["tributacao_experimental"]
        for resultado in resultados
    )

    # ======================================
    # RESULTADO FINAL
    # ======================================

    return {
        "capital": capital,

        "aporte": aporte,

        "meses": meses,

        "data_inicial": data_inicial,

        "data_resgate": resultados[0][
            "data_resgate"
        ],

        "total_investido": resultados[0][
            "total_investido"
        ],

        "quantidade_investimentos": len(
            resultados
        ),

        "maior_resultado": maior_resultado,

        "menor_resultado": menor_resultado,

        "lideres": lideres,

        "diferenca_patrimonial": diferenca,

        "classificacao": classificacao,

        "historico": historico,

        "resultados": resultados,

        "possui_tributacao_experimental": (
            possui_tributacao_experimental
        )
    }
