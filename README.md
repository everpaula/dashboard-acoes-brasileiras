# Dashboard de Ações Brasileiras — 2025

Dashboard interativo em Python para análise da cotação e performance de três ações brasileiras no ano de 2025: **Petrobras (PETR4)**, **Itaú (ITUB4)** e **Vale (VALE3)**.

## Funcionalidades

- **Visão Geral:** tabela com estatísticas resumidas, performance normalizada (base 100) e retorno acumulado
- **Análise Individual:** gráfico candlestick (OHLC), preço com média móvel e distribuição de retornos diários
- **Comparação:** preço de fechamento e volume de negociação lado a lado
- **Risco:** volatilidade rolling (21 dias anualizada), correlação entre ações e histograma de retornos

## Tech Stack

| Componente | Biblioteca |
|---|---|
| Framework Web | [Streamlit](https://streamlit.io/) |
| Gráficos | [Plotly](https://plotly.com/python/) |
| Dados de Mercado | [yfinance](https://github.com/ranaroussi/yfinance) |
| Manipulação de Dados | [Pandas](https://pandas.pydata.org/) |

## Estrutura do Projeto

```
├── app.py              # Aplicação principal (interface Streamlit)
├── data_loader.py      # Busca e processamento de dados via Yahoo Finance
├── charts.py           # Funções de criação dos gráficos Plotly
└── requirements.txt    # Dependências do projeto
```

## Como Executar

### Pré-requisitos

- Python 3.9 ou superior
- Conexão com a internet (para buscar dados da Yahoo Finance)

### Instalação

```bash
# Clone o repositório
git clone https://github.com/everpaula/dashboard-acoes-brasileiras.git
cd dashboard-acoes-brasileiras

# (Opcional) Crie um ambiente virtual
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Instale as dependências
pip install -r requirements.txt
```

### Execução

```bash
streamlit run app.py
```

O dashboard abrirá automaticamente no navegador em `http://localhost:8501`.

## Gráficos Disponíveis

| Gráfico | Descrição |
|---|---|
| Preço de Fechamento | Evolução do preço ao longo do tempo |
| Performance Normalizada | Comparação relativa com base 100 |
| Retorno Acumulado | Ganho/perda acumulado em % |
| Candlestick + Volume | Análise técnica OHLC individual |
| Preço + Média Móvel | Tendência com MM de 20, 50 ou 100 dias |
| Histograma de Retornos | Distribuição dos retornos diários |
| Volatilidade Rolling | Risco ao longo do tempo (21 dias, anualizada) |
| Correlação (Heatmap) | Diversificação entre as ações |

## Filtros Interativos

- Seletor de ações (Petrobras, Itaú, Vale)
- Filtro de período dentro de 2025
- Escolha de média móvel (20, 50 ou 100 dias)

## Licença

Este projeto é de uso livre para fins educacionais e de estudo.
