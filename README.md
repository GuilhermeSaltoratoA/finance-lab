
<div align="center">

<img src="assets/screenshots/banner.png" width="100%" alt="FinanceLab">

<br>

[![Acessar aplicação](https://img.shields.io/badge/ACESSAR_APLICAÇÃO-C5F36B?style=for-the-badge&logo=streamlit&logoColor=101713)](https://finance-lab-rfjx9wml5vz2hstfv2ttpk.streamlit.app/)

![Python](https://img.shields.io/badge/Python-3.13-101713?style=flat-square&logo=python&logoColor=C5F36B)
![Streamlit](https://img.shields.io/badge/Streamlit-101713?style=flat-square&logo=streamlit&logoColor=C5F36B)
![Plotly](https://img.shields.io/badge/Plotly-101713?style=flat-square&logo=plotly&logoColor=C5F36B)
![Pandas](https://img.shields.io/badge/Pandas-101713?style=flat-square&logo=pandas&logoColor=C5F36B)
![uv](https://img.shields.io/badge/uv-101713?style=flat-square&logo=uv&logoColor=C5F36B)

[![Release](https://img.shields.io/github/v/release/GuilhermeSaltoratoA/finance-lab?include_prereleases&style=flat-square&color=C5F36B)](https://github.com/GuilhermeSaltoratoA/finance-lab/releases)
![Licença](https://img.shields.io/badge/Licença-MIT-C5F36B?style=flat-square)
![Status](https://img.shields.io/badge/Status-Em%20desenvolvimento-C5F36B?style=flat-square)

[Sobre](#sobre) ·
[Demonstração](#demonstração) ·
[Tecnologias](#tecnologias) ·
[Arquitetura](#arquitetura) ·
[Instalação](#instalação) ·
[Roadmap](#roadmap)

</div>

## Sobre

O FinanceLab nasceu da minha vontade de aproximar
finanças e tecnologia.

Trabalhando na área financeira, comecei a explorar
como a programação pode facilitar cálculos e análises
que normalmente realizamos em planilhas.

A ideia é reunir diferentes ferramentas financeiras
em uma única aplicação, com uma interface agradável
e resultados fáceis de interpretar.

O projeto também é uma forma de colocar em prática
meus conhecimentos financeiros enquanto avanço no
desenvolvimento de software com Python.

## Demonstração

### Panorama econômico

<img src="assets/screenshots/inicio.png" width="100%" alt="Página inicial do FinanceLab">

Acompanhe os principais indicadores econômicos
brasileiros diretamente na aplicação.

Os dados são consultados por meio da API pública
do Banco Central do Brasil.

| Indicador | Referência |
|---|---|
| CDI | Taxa anualizada |
| Selic | Meta anual |
| IPCA | Inflação acumulada em 12 meses |
| TR | Taxa referencial mensal |

A integração possui cache de consultas, atualização
manual, tratamento de falhas e identificação das
datas de referência.

### Simulador de renda fixa

<img src="assets/screenshots/investimentos.png" width="100%" alt="Simulador de investimentos">

Simule diferentes cenários de investimento,
ajustando o capital inicial, os aportes mensais,
a rentabilidade e o prazo da aplicação.

O simulador apresenta o patrimônio bruto e líquido,
permitindo visualizar o impacto dos rendimentos
e dos impostos sobre o resultado final.

### Modalidades de investimento

<img src="assets/screenshots/modalidades.png" width="100%" alt="Modalidades de investimento disponíveis">

Cada modalidade possui parâmetros específicos
de acordo com sua forma de rentabilidade.

| Investimento | Rentabilidade |
|---|---|
| CDB pós-fixado | Percentual do CDI |
| CDB prefixado | Taxa anual fixa |
| CDB IPCA+ | Inflação + taxa real |
| LCI | Percentual do CDI |
| LCA | Percentual do CDI |
| Personalizado | Taxa definida pelo usuário |

As taxas utilizadas nas projeções podem ser
personalizadas pelo usuário.

### Evolução patrimonial

<img src="assets/screenshots/graficos.png" width="100%" alt="Gráfico de evolução patrimonial">

Acompanhe o crescimento do patrimônio ao longo
do tempo por meio de gráficos interativos.

A visualização permite comparar:

- Capital investido.
- Patrimônio bruto.
- Patrimônio líquido.
- Rendimentos acumulados.

### Rentabilidade e tributação

<img src="assets/screenshots/tributacao.png" width="100%" alt="Rentabilidade e tributação dos investimentos">

O simulador apresenta estimativas de Imposto
de Renda e IOF, considerando o prazo individual
de cada aporte realizado.

Também é possível consultar o detalhamento mensal
da aplicação e dos encargos financeiros.

As premissas tributárias podem ser ajustadas
conforme o cenário da simulação.

## Tecnologias

<div align="center">

<img src="https://skillicons.dev/icons?i=python,html,css,git,github,vscode&theme=dark" alt="Tecnologias utilizadas">

<br><br>

<img src="https://img.shields.io/badge/Streamlit-101713?style=for-the-badge&logo=streamlit&logoColor=C5F36B">
<img src="https://img.shields.io/badge/Pandas-101713?style=for-the-badge&logo=pandas&logoColor=C5F36B">
<img src="https://img.shields.io/badge/Plotly-101713?style=for-the-badge&logo=plotly&logoColor=C5F36B">
<img src="https://img.shields.io/badge/Playwright-101713?style=for-the-badge&logo=playwright&logoColor=C5F36B">

</div>

<br>

| Tecnologia | Aplicação |
|---|---|
| Python | Matemática financeira e lógica |
| Streamlit | Desenvolvimento da interface |
| Pandas | Manipulação de dados |
| Plotly | Visualização interativa |
| Requests | Integração com APIs REST |
| HTML e CSS | Identidade visual e animações |
| uv | Ambiente e dependências |
| Playwright | Automação de capturas |
| Git e GitHub | Controle de versão |

## Arquitetura

A aplicação possui uma estrutura modular,
separando a interface dos cálculos financeiros,
da tributação e da integração com serviços externos.

```mermaid
flowchart TD
    A["FinanceLab - Streamlit"]
    B["Simulador de investimentos"]
    C["Painel econômico"]
    D["Motor de renda fixa"]
    E["Tributação - IR e IOF"]
    F["Indicadores econômicos"]
    G["API Banco Central"]

    A --> B
    A --> C
    B --> D
    D --> E
    C --> F
    F --> G

    classDef principal fill:#C5F36B,color:#101713,stroke:#C5F36B
    classDef modulo fill:#1C2720,color:#F5F8F4,stroke:#819287

    class A principal
    class B,C,D,E,F,G modulo
```

<details>
<summary>Estrutura de arquivos</summary>

<br>

```text
finance-lab/
├── .streamlit/
│   └── config.toml
├── assets/
│   ├── screenshots/
│   │   ├── banner.png
│   │   ├── inicio.png
│   │   ├── indicadores.png
│   │   ├── investimentos.png
│   │   ├── modalidades.png
│   │   ├── graficos.png
│   │   └── tributacao.png
│   └── style.css
├── scripts/
│   └── capturar_telas.py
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

</details>

## Instalação

A aplicação está disponível online e pode ser
utilizada sem instalar nenhuma dependência.

<div align="center">

[![Experimentar FinanceLab](https://img.shields.io/badge/EXPERIMENTAR_FINANCELAB-C5F36B?style=for-the-badge&logo=streamlit&logoColor=101713)](https://finance-lab-rfjx9wml5vz2hstfv2ttpk.streamlit.app/)

</div>

### Executando localmente

Com Git e uv instalados, clone o repositório:

```bash
git clone https://github.com/GuilhermeSaltoratoA/finance-lab.git
cd finance-lab
```

Configure o ambiente:

```bash
uv python install 3.13
uv sync
```

Inicie a aplicação:

```bash
uv run streamlit run app.py
```

Acesse `http://localhost:8501` no navegador.

## Roadmap

O FinanceLab continua evoluindo conforme avanço
nos estudos de programação e finanças.

### Investimentos

- [x] Simulador de juros compostos
- [x] Simulação com aportes mensais
- [x] Simulador de renda fixa
- [x] Rentabilidade prefixada, CDI e IPCA+
- [x] Estimativas de IR e IOF
- [x] Tributação individual por aporte
- [x] Gráficos interativos
- [ ] Preenchimento automático das taxas
- [ ] Tesouro Direto
- [ ] Poupança
- [ ] Comparador de investimentos

### Ferramentas financeiras

- [ ] Simulador de financiamentos SAC
- [ ] Simulador de financiamentos Price
- [ ] Calculadora de juros e multas
- [ ] Simulador de Reforma Tributária — CBS e IBS
- [ ] Exportação de resultados em Excel e PDF

### Tecnologia e qualidade

- [x] Identidade visual personalizada
- [x] Navegação e animações
- [x] Integração com Banco Central
- [x] Cache e tratamento de falhas
- [x] Automação de screenshots
- [x] Publicação da aplicação
- [ ] Validação completa das regras tributárias
- [ ] Testes automatizados
- [ ] Integração contínua com GitHub Actions
- [ ] Melhorias de responsividade

## Fonte dos dados

Os indicadores econômicos são obtidos por meio
do Sistema Gerenciador de Séries Temporais (SGS)
do Banco Central do Brasil.

[Portal de Dados Abertos do Banco Central](https://dadosabertos.bcb.gov.br/)

## Considerações

O FinanceLab é um projeto educacional e de
desenvolvimento pessoal.

As simulações utilizam premissas simplificadas
de rentabilidade e tributação, não considerando
todas as particularidades dos produtos financeiros,
como carência, liquidez, tarifas e oscilações
futuras dos indicadores.

As regras tributárias ainda estão em processo
de validação.

Os resultados não constituem recomendações
de investimento ou garantias de rentabilidade.

Os valores apresentados nas imagens são
ilustrativos ou correspondem à data da captura.

## Autor

**Guilherme Alves**

Profissional da área financeira com interesse em
programação, análise de dados e automação de processos.

[![GitHub](https://img.shields.io/badge/GuilhermeSaltoratoA-101713?style=for-the-badge&logo=github&logoColor=C5F36B)](https://github.com/GuilhermeSaltoratoA)

---

<div align="center">

**financelab.**

Simule. Analise. Planeje.

Projeto de código aberto sob a [licença MIT](LICENSE).

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:101713,100:C5F36B&height=100&section=footer" width="100%" alt="">

</div>
