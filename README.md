
<div align="center">

# FinanceLab

Finanças, tecnologia e análise de dados.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=flat-square&logo=plotly&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white)
![MIT](https://img.shields.io/badge/Licença-MIT-84CC16?style=flat-square)
![Versão](https://img.shields.io/badge/Versão-0.1.0-84CC16?style=flat-square)

<img src="assets/screenshots/inicio.png" alt="Interface do FinanceLab" width="100%">

</div>

## Sobre

Trabalhando na área financeira, comecei a me interessar
por como a programação pode facilitar cálculos e análises
que normalmente fazemos em planilhas.

O FinanceLab surgiu dessa ideia. É um projeto pessoal
em que utilizo Python para desenvolver ferramentas
financeiras interativas, enquanto aprofundo meus
conhecimentos em desenvolvimento de software.

A proposta é reunir diferentes ferramentas financeiras
em uma única aplicação, com uma interface inspirada
em bancos digitais.

## Investimentos

O simulador permite explorar diferentes modalidades
de renda fixa e acompanhar a evolução do patrimônio
ao longo do tempo.

Modalidades disponíveis:

- CDB pós-fixado, vinculado ao CDI.
- CDB prefixado.
- CDB IPCA+.
- LCI e LCA vinculadas ao CDI.
- Simulação com taxa personalizada.

Além da rentabilidade, o simulador apresenta:

- Projeção com aportes mensais.
- Patrimônio bruto e líquido.
- Estimativas de Imposto de Renda e IOF.
- Tributação individual por aporte.
- Gráficos de evolução patrimonial.
- Detalhamento mensal dos resultados.

## Indicadores econômicos

O FinanceLab consulta dados públicos do Banco Central
do Brasil por meio da API do Sistema Gerenciador
de Séries Temporais (SGS).

| Indicador | Referência |
|---|---|
| CDI | Taxa anualizada |
| Selic | Meta anual |
| IPCA | Inflação acumulada em 12 meses |
| TR | Taxa referencial |

As consultas possuem cache, tratamento de falhas
e identificação das datas de referência.

Fonte: [Banco Central do Brasil](https://dadosabertos.bcb.gov.br/).

## Tecnologias

| Tecnologia | Utilização |
|---|---|
| Python | Lógica e cálculos financeiros |
| Streamlit | Interface web |
| Pandas | Manipulação de dados |
| Plotly | Gráficos interativos |
| Requests | Integração com APIs |
| HTML e CSS | Identidade visual e animações |
| uv | Gerenciamento de dependências |
| Git e GitHub | Controle de versão |

## Como executar

Clone o repositório:

```bash
git clone https://github.com/GuilhermeSaltoratoA/finance-lab.git
cd finance-lab
```

Com o uv instalado, configure o ambiente:

```bash
uv python install 3.13
uv sync
```

Execute a aplicação:

```bash
uv run streamlit run app.py
```

Acesse [localhost:8501](http://localhost:8501).

## Estrutura do projeto

```text
finance-lab/
├── .streamlit/
│   └── config.toml
├── assets/
│   ├── screenshots/
│   │   └── inicio.png
│   └── style.css
├── src/
│   ├── __init__.py
│   ├── calculos.py
│   ├── formatacao.py
│   ├── renda_fixa.py
│   ├── tributacao.py
│   ├── investimentos.py
│   ├── indicadores.py
│   └── mercado.py
├── app.py
├── pyproject.toml
├── uv.lock
├── LICENSE
└── README.md
```

## Desenvolvimento

O projeto está em desenvolvimento e recebe melhorias
conforme avanço nos estudos de programação e finanças.

- [x] Simulador de juros compostos
- [x] Simulação de renda fixa
- [x] Rentabilidade prefixada, CDI e IPCA+
- [x] Estimativas de IR e IOF
- [x] Tributação individual dos aportes
- [x] Gráficos interativos
- [x] Identidade visual e animações
- [x] Integração com a API do Banco Central
- [ ] Validação completa das regras tributárias
- [ ] Preenchimento automático das taxas de referência
- [ ] Tesouro Direto e poupança
- [ ] Comparador de investimentos
- [ ] Simulador de financiamentos SAC e Price
- [ ] Calculadora de juros e multas
- [ ] Simulador de CBS e IBS
- [ ] Exportação de resultados
- [ ] Testes automatizados
- [ ] Integração contínua

## Limitações

As simulações utilizam premissas simplificadas de
rentabilidade e tributação.

Não são consideradas todas as particularidades de
cada produto financeiro, como carência, liquidez,
vencimento, tarifas e oscilações futuras das taxas.

As regras tributárias ainda estão em processo de
validação.

O projeto possui finalidade educacional e não
constitui recomendação de investimento.

## Autor

**Guilherme Alves**

Profissional da área financeira com interesse em
programação, análise de dados e automação de processos.

[GitHub](https://github.com/GuilhermeSaltoratoA)

---

Distribuído sob a [licença MIT](LICENSE).
