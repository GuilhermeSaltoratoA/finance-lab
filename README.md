
<div align="center">

# FinanceLab

Ferramentas financeiras para simular, analisar e planejar.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=flat-square&logo=plotly&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white)
![Licença](https://img.shields.io/badge/Licença-MIT-84CC16?style=flat-square)

</div>

## Sobre

O FinanceLab nasceu da minha vontade de unir duas áreas
que me interessam: finanças e tecnologia.

A ideia é transformar cálculos financeiros que normalmente
são feitos em planilhas em ferramentas interativas,
com uma interface simples e agradável de utilizar.

Estou desenvolvendo o projeto em Python, explorando
frameworks, visualização de dados e boas práticas de
programação. O desenvolvimento acontece de forma
incremental, com novas funcionalidades e melhorias
registradas ao longo dos commits.

## Funcionalidades

Atualmente, o FinanceLab conta com um simulador de
investimentos que permite:

- Calcular juros compostos com aportes mensais.
- Simular diferentes taxas e períodos.
- Comparar o capital investido com os rendimentos.
- Acompanhar a evolução patrimonial por meio de gráficos.
- Consultar o detalhamento dos resultados mês a mês.

A interface foi inspirada em bancos digitais, com tema
escuro, navegação horizontal e componentes personalizados.

## Tecnologias

| Tecnologia | Aplicação |
|---|---|
| Python | Cálculos e lógica financeira |
| Streamlit | Interface da aplicação |
| Pandas | Tratamento de dados |
| Plotly | Gráficos interativos |
| HTML e CSS | Personalização visual |
| uv | Gerenciamento de dependências |

## Executando localmente

Com o Git e o uv instalados, clone o repositório:

```bash
git clone https://github.com/GuilhermeSaltoratoA/finance-lab.git
cd finance-lab
```

Configure o ambiente e instale as dependências:

```bash
uv python install 3.13
uv sync
```

Inicie a aplicação:

```bash
uv run streamlit run app.py
```

Acesse `http://localhost:8501` no navegador.

## Estrutura

```text
finance-lab/
├── .streamlit/
│   └── config.toml
├── assets/
│   └── style.css
├── src/
│   ├── __init__.py
│   ├── calculos.py
│   └── formatacao.py
├── app.py
├── pyproject.toml
├── uv.lock
└── README.md
```

A lógica dos cálculos financeiros fica separada da
interface, facilitando a manutenção e a implementação
de novas ferramentas.

## Próximos passos

- [x] Simulador de investimentos
- [x] Juros compostos e aportes mensais
- [x] Gráficos interativos
- [x] Identidade visual e animações
- [ ] Simulador de financiamentos SAC e Price
- [ ] Calculadora de juros e multas
- [ ] Exportação de resultados
- [ ] Testes automatizados
- [ ] Publicação da aplicação

## Autor

**Guilherme Alves**

Profissional da área financeira, explorando o
desenvolvimento de software e a aplicação da tecnologia
na resolução de problemas financeiros.

[GitHub](https://github.com/GuilhermeSaltoratoA)

---

Projeto de código aberto sob a [licença MIT](LICENSE).

As simulações possuem finalidade educacional e não
constituem recomendações de investimento.
