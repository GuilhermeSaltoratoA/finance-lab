
<div align="center">

# finance<span>lab.</span>

### Laboratório de ferramentas financeiras

*Planeje, simule e entenda suas finanças.*

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![uv](https://img.shields.io/badge/uv-7544B8?style=for-the-badge&logo=uv&logoColor=white)

![Licença](https://img.shields.io/badge/Licença-MIT-22C55E?style=flat-square)
![Status](https://img.shields.io/badge/Status-Em%20desenvolvimento-EAB308?style=flat-square)
![Versão](https://img.shields.io/badge/Versão-0.1.0-C5F36B?style=flat-square)

[Sobre](#-sobre-o-projeto) •
[Funcionalidades](#-funcionalidades) •
[Tecnologias](#-tecnologias) •
[Instalação](#-instalação) •
[Roadmap](#-roadmap)

</div>

---

## 📖 Sobre o projeto

O **FinanceLab** é uma plataforma de ferramentas financeiras
desenvolvida para simplificar cálculos, simular investimentos
e facilitar a análise de diferentes cenários financeiros.

O projeto combina programação, matemática financeira,
análise de dados e visualização interativa em uma interface
moderna inspirada em bancos digitais.

Seu objetivo é disponibilizar ferramentas intuitivas que
auxiliem no planejamento e na compreensão das finanças.

---

## ✨ Funcionalidades

### 📈 Investimentos

- Simulação de juros compostos.
- Definição de capital inicial.
- Simulação com aportes mensais.
- Personalização da taxa de rendimento.
- Projeção do patrimônio ao longo do tempo.
- Comparação entre capital investido e rendimentos.
- Gráficos interativos.
- Detalhamento mensal da evolução patrimonial.

### 🏦 Financiamentos

> 🚧 Em desenvolvimento.

- Sistema de Amortização Constante (SAC).
- Sistema Price.
- Simulação de parcelas.
- Comparação entre sistemas de amortização.
- Análise do custo total do financiamento.

### 🧮 Juros e multas

> 🚧 Em desenvolvimento.

- Cálculo de juros por atraso.
- Cálculo de multas.
- Atualização de valores.
- Detalhamento dos encargos financeiros.

---

## 🎨 Interface

O FinanceLab possui uma identidade visual inspirada
em plataformas bancárias digitais.

- Tema escuro com detalhes em verde-lima.
- Navegação horizontal.
- Cartões financeiros personalizados.
- Animações e transições suaves.
- Gráficos interativos.
- Suporte à preferência de movimento reduzido.

---

## 🛠️ Tecnologias

| Tecnologia | Finalidade |
| :--- | :--- |
| Python | Linguagem principal e cálculos financeiros |
| Streamlit | Desenvolvimento da aplicação web |
| Pandas | Manipulação e organização de dados |
| Plotly | Visualização interativa de dados |
| HTML | Estruturação de componentes visuais |
| CSS | Estilização e animações |
| Streamlit Option Menu | Navegação entre páginas |
| uv | Gerenciamento de ambiente e dependências |
| Git | Controle de versão |
| GitHub | Hospedagem do código-fonte |

---

## 📂 Estrutura do projeto

```text
finance-lab/
│
├── .streamlit/
│   └── config.toml
│
├── assets/
│   └── style.css
│
├── src/
│   ├── __init__.py
│   ├── calculos.py
│   └── formatacao.py
│
├── app.py
├── pyproject.toml
├── uv.lock
├── .gitignore
├── LICENSE
└── README.md
```

| Arquivo | Responsabilidade |
| :--- | :--- |
| `app.py` | Interface e navegação da aplicação |
| `calculos.py` | Funções de matemática financeira |
| `formatacao.py` | Formatação de valores monetários |
| `style.css` | Identidade visual e animações |
| `config.toml` | Configurações do Streamlit |
| `pyproject.toml` | Configuração e dependências do projeto |
| `uv.lock` | Controle das versões das dependências |

---

## 🚀 Instalação

### Pré-requisitos

- Python 3.13
- Git
- uv

### 1. Clonar o repositório

```bash
git clone https://github.com/GuilhermeSaltoratoA/finance-lab.git
```

### 2. Acessar o diretório

```bash
cd finance-lab
```

### 3. Instalar as dependências

```bash
uv sync
```

### 4. Executar a aplicação

```bash
uv run streamlit run app.py
```

A aplicação estará disponível no endereço:

[http://localhost:8501](http://localhost:8501)

---

## 🗺️ Roadmap

### Fundação

- [x] Configuração do ambiente de desenvolvimento
- [x] Estruturação do projeto
- [x] Configuração do Git e GitHub
- [x] Gerenciamento de dependências com uv

### Funcionalidades

- [x] Simulador de juros compostos
- [x] Simulação com aportes mensais
- [x] Gráficos interativos
- [x] Detalhamento mensal
- [ ] Simulador de financiamentos SAC
- [ ] Simulador de financiamentos Price
- [ ] Calculadora de juros e multas
- [ ] Exportação de resultados

### Interface

- [x] Identidade visual personalizada
- [x] Navegação horizontal
- [x] Página inicial
- [x] Cartões financeiros
- [x] Animações e transições
- [ ] Atalhos interativos na página inicial
- [ ] Aprimoramento da responsividade

### Qualidade e publicação

- [ ] Testes automatizados com pytest
- [ ] Padronização de código com Ruff
- [ ] Integração contínua com GitHub Actions
- [ ] Publicação no Streamlit Community Cloud

---

## 📚 Aprendizados

Este projeto tem como objetivo desenvolver e consolidar
conhecimentos nas seguintes áreas:

- Programação em Python.
- Matemática financeira.
- Análise e visualização de dados.
- Desenvolvimento de aplicações web.
- Organização e arquitetura de código.
- Controle de versão com Git.
- Documentação de projetos.
- Testes e boas práticas de desenvolvimento.

---

## ⚠️ Aviso

Os resultados apresentados pelo FinanceLab possuem caráter
educacional e informativo.

As simulações são estimativas e não representam
recomendações de investimentos ou garantias de rentabilidade.

---

## 📄 Licença

Este projeto está licenciado sob a licença MIT.

Consulte o arquivo [LICENSE](LICENSE) para mais informações.

---

## 👨‍💻 Desenvolvedor

**Guilherme Alves**

Projeto desenvolvido para aplicar conhecimentos de
programação, tecnologia e matemática financeira.

[![GitHub](https://img.shields.io/badge/GitHub-GuilhermeSaltoratoA-181717?style=for-the-badge&logo=github)](https://github.com/GuilhermeSaltoratoA)

---

<div align="center">

**FinanceLab © 2026**

Desenvolvido com Python, dedicação e aprendizado contínuo.

⭐ Se você gostou do projeto, considere deixar uma estrela!

</div>
