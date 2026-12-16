
<div align="center">

<img src="assets/screenshots/banner.png" width="100%" alt="FinanceLab">

<br>

[![Acessar aplicação](https://img.shields.io/badge/ACESSAR_APLICAÇÃO-C5F36B?style=for-the-badge&logo=streamlit&logoColor=101713)](https://finance-lab-rfjx9wml5vz2hstfv2ttpk.streamlit.app/)

![Python](https://img.shields.io/badge/Python-3.13-101713?style=flat-square&logo=python&logoColor=C5F36B)
![Streamlit](https://img.shields.io/badge/Streamlit-101713?style=flat-square&logo=streamlit&logoColor=C5F36B)
![Plotly](https://img.shields.io/badge/Plotly-101713?style=flat-square&logo=plotly&logoColor=C5F36B)
![Pandas](https://img.shields.io/badge/Pandas-101713?style=flat-square&logo=pandas&logoColor=C5F36B)
![MIT](https://img.shields.io/badge/Licença-MIT-C5F36B?style=flat-square)

[![Release](https://img.shields.io/github/v/release/GuilhermeSaltoratoA/finance-lab?include_prereleases&style=flat-square&color=C5F36B)](https://github.com/GuilhermeSaltoratoA/finance-lab/releases)
![Status](https://img.shields.io/badge/Status-Em%20desenvolvimento-C5F36B?style=flat-square)

[Sobre](#sobre) ·
[Demonstração](#demonstração) ·
[Tecnologias](#tecnologias) ·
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

## Demonstração

### Panorama econômico

<img src="assets/screenshots/inicio.png" width="100%" alt="Página inicial do FinanceLab">

Acompanhe CDI, Selic, IPCA e TR por meio da integração
com a API pública do Banco Central do Brasil.

Os indicadores possuem datas de referência, cache
de consultas e atualização manual.

### Simulador de renda fixa

<img src="assets/screenshots/investimentos.png" width="100%" alt="Simulador de investimentos">

Explore diferentes modalidades de investimento,
ajustando o capital inicial, os aportes mensais,
a rentabilidade e o prazo da aplicação.

| Investimento | Rentabilidade |
|---|---|
| CDB pós-fixado | Percentual do CDI |
| CDB prefixado | Taxa anual fixa |
| CDB IPCA+ | Inflação + taxa real |
| LCI | Percentual do CDI |
| LCA | Percentual do CDI |
| Personalizado | Taxa definida pelo usuário |

### Evolução patrimonial

<img src="assets/screenshots/graficos.png" width="100%" alt="Gráfico de evolução patrimonial">

Visualize o crescimento do patrimônio ao longo
do tempo e compare o capital investido com
os resultados brutos e líquidos.

### Rentabilidade e tributação

<img src="assets/screenshots/tributacao.png" width="100%" alt="Indicadores de rentabilidade e tributação">

O simulador apresenta estimativas de IR e IOF,
considerando o prazo individual de cada aporte.

Também permite consultar a evolução mensal
e o detalhamento dos encargos financeiros.

## Tecnologias

<div align="center">

<img src="https://skillicons.dev/icons?i=python,html,css,git,github,vscode&theme=dark" alt="Tecnologias">

</div>

<br>

| Tecnologia | Aplicação |
|---|---|
| Python | Matemática financeira e lógica |
| Streamlit | Desenvolvimento da interface |
| Pandas | Manipulação de dados |
| Plotly | Visualização interativa |
| Requests | Consumo de APIs REST |
| HTML e CSS | Identidade visual e animações |
| uv | Ambiente e dependências |
| Playwright | Automação de capturas da aplicação |

## Arquitetura

A lógica financeira é separada da interface,
facilitando a manutenção e a implementação
de novas funcionalidades.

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

## Instalação

Com Git e uv instalados, execute:

```bash
git clone https://github.com/GuilhermeSaltoratoA/finance-lab.git
cd finance-lab
uv python install 3.13
uv sync
uv run streamlit run app.py
```

A aplicação estará disponível em `http://localhost:8501`.

Também é possível acessar a versão publicada sem
instalar nenhuma dependência.

[Experimentar FinanceLab](https://finance-lab-rfjx9wml5vz2hstfv2ttpk.streamlit.app/)

## Roadmap

O projeto continua evoluindo conforme avanço
nos estudos de programação e finanças.

- [x] Simulador de renda fixa
- [x] Juros compostos e aportes mensais
- [x] Rentabilidade prefixada, CDI e IPCA+
- [x] Estimativas de IR e IOF
- [x] Tributação individual por aporte
- [x] Integração com Banco Central
- [x] Gráficos interativos
- [x] Interface personalizada
- [x] Publicação da aplicação
- [ ] Preenchimento automático das taxas
- [ ] Tesouro Direto e poupança
- [ ] Comparador de investimentos
- [ ] Financiamentos SAC e Price
- [ ] Calculadora de juros e multas
- [ ] Simulador de CBS e IBS
- [ ] Exportação de resultados
- [ ] Testes automatizados
- [ ] Validação completa das regras tributárias

## Considerações

O FinanceLab é um projeto educacional.

As simulações utilizam premissas simplificadas
e não consideram todas as particularidades dos
produtos financeiros, como carência, liquidez,
tarifas e oscilações futuras dos indicadores.

Os resultados não constituem recomendações de
investimento. Os valores apresentados nas imagens
são exemplos de simulação ou registros históricos.

## Autor

**Guilherme Alves**

Finanças, programação, análise de dados e automação.

[![GitHub](https://img.shields.io/badge/GuilhermeSaltoratoA-101713?style=for-the-badge&logo=github&logoColor=C5F36B)](https://github.com/GuilhermeSaltoratoA)

---

<div align="center">

**finance lab.**

Simule. Analise. Planeje.

[Licença MIT](LICENSE)

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:101713,100:C5F36B&height=100&section=footer" width="100%" alt="">

</div>
