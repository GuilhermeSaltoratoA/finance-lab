
<div align="center">

<img src="assets/screenshots/banner.png" alt="FinanceLab" width="100%">

<br>

![Python](https://img.shields.io/badge/Python-3.13-21262D?style=flat-square&logo=python&logoColor=C5F36B)
![Streamlit](https://img.shields.io/badge/Streamlit-21262D?style=flat-square&logo=streamlit&logoColor=C5F36B)
![MIT](https://img.shields.io/badge/Licença-MIT-21262D?style=flat-square)
[![Release](https://img.shields.io/github/v/release/GuilhermeSaltoratoA/finance-lab?include_prereleases&style=flat-square&color=21262D)](https://github.com/GuilhermeSaltoratoA/finance-lab/releases)

<br>

[![Experimentar aplicação](https://img.shields.io/badge/Experimentar%20aplicação%20↗-C5F36B?style=for-the-badge&logo=streamlit&logoColor=101713)](https://finance-lab-rfjx9wml5vz2hstfv2ttpk.streamlit.app/)

</div>

## Sobre

O FinanceLab é um projeto pessoal que une minha experiência
na área financeira ao desenvolvimento de software.

A ideia é transformar cálculos que normalmente fazemos
em planilhas em ferramentas financeiras interativas,
explorando Python, análise de dados e novas tecnologias.

## Por dentro do FinanceLab

<table>
<tr>
<td width="50%" align="center">

**Panorama econômico**

<img src="assets/screenshots/inicio.png" alt="Panorama econômico" width="100%">

<sub>CDI, Selic, IPCA e TR diretamente do Banco Central.</sub>

</td>
<td width="50%" align="center">

**Simulador de renda fixa**

<img src="assets/screenshots/investimentos.png" alt="Simulador de renda fixa" width="100%">

<sub>Simulações com CDB, LCI, LCA e taxas personalizadas.</sub>

</td>
</tr>
<tr>
<td width="50%" align="center">

**Evolução patrimonial**

<img src="assets/screenshots/graficos.png" alt="Evolução patrimonial" width="100%">

<sub>Comparação entre capital investido e patrimônio bruto e líquido.</sub>

</td>
<td width="50%" align="center">

**Rentabilidade e tributação**

<img src="assets/screenshots/tributacao.png" alt="Rentabilidade e tributação" width="100%">

<sub>Estimativas de IR e IOF com cálculo individual por aporte.</sub>

</td>
</tr>
</table>

<details>
<summary><b>Conheça as modalidades de investimento</b></summary>

<br>

<img src="assets/screenshots/modalidades.png" alt="Modalidades disponíveis" width="100%">

- CDB pós-fixado — percentual do CDI.
- CDB prefixado — taxa anual fixa.
- CDB IPCA+ — inflação e taxa real.
- LCI e LCA — percentual do CDI.
- Personalizado — taxa definida pelo usuário.

</details>

## Stack tecnológica

<div align="center">

<img src="https://skillicons.dev/icons?i=python,html,css,git,github,vscode&theme=dark" alt="Stack tecnológica">

<br><br>

<img src="https://img.shields.io/badge/Streamlit-21262D?style=for-the-badge&logo=streamlit&logoColor=C5F36B">
<img src="https://img.shields.io/badge/Pandas-21262D?style=for-the-badge&logo=pandas&logoColor=C5F36B">
<img src="https://img.shields.io/badge/Plotly-21262D?style=for-the-badge&logo=plotly&logoColor=C5F36B">
<img src="https://img.shields.io/badge/uv-21262D?style=for-the-badge&logo=uv&logoColor=C5F36B">

</div>

## Desenvolvimento

<details>
<summary><b>Executar localmente</b></summary>

<br>

Com Git e uv instalados:

```bash
git clone https://github.com/GuilhermeSaltoratoA/finance-lab.git
cd finance-lab
uv python install 3.13
uv sync
uv run streamlit run app.py
```

Acesse http://localhost:8501 no navegador.

</details>

<details>
<summary><b>Arquitetura do projeto</b></summary>

<br>

A interface, os cálculos financeiros e a integração
com serviços externos são organizados em módulos
independentes.

```text
finance-lab/
├── .streamlit/
│   └── config.toml
├── assets/
│   ├── screenshots/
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

Os indicadores econômicos são consultados por meio
da API pública do Sistema Gerenciador de Séries
Temporais (SGS) do Banco Central.

[Portal de Dados Abertos do Banco Central](https://dadosabertos.bcb.gov.br/)

</details>

<details>
<summary><b>Roadmap de desenvolvimento</b></summary>

<br>

**Implementado**

- [x] Simulador de renda fixa
- [x] Juros compostos e aportes mensais
- [x] Rentabilidade prefixada, CDI e IPCA+
- [x] Estimativas de IR e IOF por aporte
- [x] Gráficos interativos
- [x] Integração com Banco Central
- [x] Interface personalizada e animações
- [x] Capturas assistidas com Playwright
- [x] Publicação no Streamlit Community Cloud

**Próximas etapas**

- [ ] Preenchimento automático das taxas
- [ ] Tesouro Direto e poupança
- [ ] Comparador de investimentos
- [ ] Financiamentos SAC e Price
- [ ] Calculadora de juros e multas
- [ ] Simulador de CBS e IBS
- [ ] Exportação em Excel e PDF
- [ ] Validação das regras tributárias
- [ ] Testes automatizados
- [ ] GitHub Actions

</details>

<details>
<summary><b>Limitações das simulações</b></summary>

<br>

O FinanceLab possui finalidade educacional.

As projeções utilizam premissas simplificadas de
rentabilidade e tributação. Não consideram todas
as particularidades dos produtos financeiros,
como carência, liquidez, tarifas e oscilações
futuras dos indicadores.

As regras tributárias ainda estão em processo
de validação.

Os resultados não constituem recomendações de
investimento ou garantias de rentabilidade.

As imagens apresentam exemplos ilustrativos e
dados referentes à data das capturas.

</details>

---

<div align="center">

**Guilherme Alves**

Finanças & Tecnologia

[![GitHub](https://img.shields.io/badge/GuilhermeSaltoratoA-21262D?style=flat-square&logo=github&logoColor=C5F36B)](https://github.com/GuilhermeSaltoratoA)

<sub>Open source · <a href="LICENSE">MIT</a></sub>

</div>
