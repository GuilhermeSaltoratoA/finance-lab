
<div align="center">

# FinanceLab

Finanças, tecnologia e análise de dados.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=flat-square&logo=plotly&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white)
![MIT](https://img.shields.io/badge/Licença-MIT-84CC16?style=flat-square)

<br>

<img src="assets/screenshots/inicio.png" alt="Interface do FinanceLab" width="100%">

</div>

## Sobre o projeto

Trabalhando na área financeira, comecei a me interessar
por como a programação pode facilitar cálculos e análises
que normalmente fazemos em planilhas.

O FinanceLab surgiu dessa ideia. É um projeto pessoal
em que estou utilizando Python para desenvolver ferramentas
financeiras interativas, enquanto aprendo mais sobre
desenvolvimento de software.

A proposta é reunir diferentes simuladores financeiros
em uma única aplicação, com uma interface inspirada
em bancos digitais.

## O que já funciona

O simulador de investimentos permite informar um capital
inicial, aportes mensais, taxa de rendimento e período
para acompanhar a evolução do patrimônio.

- Cálculo de juros compostos.
- Simulação com aportes mensais.
- Comparação entre valores investidos e rendimentos.
- Gráficos interativos.
- Detalhamento mensal dos resultados.

## Tecnologias

| Tecnologia | Utilização |
|---|---|
| Python | Lógica e cálculos financeiros |
| Streamlit | Interface web |
| Pandas | Manipulação de dados |
| Plotly | Gráficos interativos |
| HTML e CSS | Identidade visual e animações |
| uv | Gerenciamento de dependências |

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
│   └── formatacao.py
├── app.py
├── pyproject.toml
├── uv.lock
├── LICENSE
└── README.md
```

## Desenvolvimento

O projeto ainda está em desenvolvimento.
Pretendo adicionar novas ferramentas conforme avanço
nos estudos de Python e matemática financeira.

- [x] Simulador de investimentos
- [x] Juros compostos e aportes mensais
- [x] Gráficos interativos
- [x] Interface personalizada
- [ ] Simulador de financiamentos SAC e Price
- [ ] Calculadora de juros e multas
- [ ] Exportação de resultados
- [ ] Testes automatizados
- [ ] Publicação da aplicação

## Autor

**Guilherme Alves**

Profissional da área financeira com interesse em
programação, análise de dados e automação de processos.

[GitHub](https://github.com/GuilhermeSaltoratoA)

---

Distribuído sob a [licença MIT](LICENSE).

As simulações têm finalidade educacional e não
constituem recomendações de investimento.
