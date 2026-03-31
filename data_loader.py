import pandas as pd
import numpy as np
import streamlit as st
import yfinance as yf

TICKERS = {
    "PETR4.SA": "Petrobras",
    "ITUB4.SA": "Itaú",
    "VALE3.SA": "Vale",
}

START_DATE = "2025-01-01"
END_DATE = "2025-12-31"

COLORS = {
    "Petrobras": "#00A651",
    "Itaú": "#003DA5",
    "Vale": "#F58220",
}


@st.cache_data(ttl=3600)
def fetch_stock_data(tickers=None, start=START_DATE, end=END_DATE):
    """Busca dados OHLCV para cada ticker via yfinance."""
    if tickers is None:
        tickers = TICKERS

    data = {}
    for ticker, name in tickers.items():
        try:
            df = yf.download(ticker, start=start, end=end, progress=False)
            if df.empty:
                st.warning(f"Nenhum dado encontrado para {name} ({ticker}).")
                continue
            # yfinance pode retornar MultiIndex quando baixa um ticker só
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            data[name] = df
        except Exception as e:
            st.error(f"Erro ao buscar dados de {name} ({ticker}): {e}")
    return data


def compute_normalized(data):
    """Normaliza preços de fechamento para base 100 no primeiro dia."""
    closes = {}
    for name, df in data.items():
        close = df["Close"].dropna()
        if len(close) > 0:
            closes[name] = (close / close.iloc[0]) * 100
    return pd.DataFrame(closes)


def compute_daily_returns(data):
    """Calcula retornos diários percentuais."""
    closes = {}
    for name, df in data.items():
        closes[name] = df["Close"]
    combined = pd.DataFrame(closes)
    return combined.pct_change().dropna()


def compute_cumulative_returns(data):
    """Calcula retorno acumulado em percentual."""
    daily = compute_daily_returns(data)
    return ((1 + daily).cumprod() - 1) * 100


def compute_summary_stats(data):
    """Gera tabela resumo com estatísticas de cada ação."""
    rows = []
    for name, df in data.items():
        close = df["Close"].dropna()
        volume = df["Volume"].dropna()
        if len(close) < 2:
            continue

        start_price = close.iloc[0]
        end_price = close.iloc[-1]
        returns = close.pct_change().dropna()

        rows.append({
            "Ação": name,
            "Preço Inicial (R$)": round(float(start_price), 2),
            "Preço Final (R$)": round(float(end_price), 2),
            "Mínima (R$)": round(float(close.min()), 2),
            "Máxima (R$)": round(float(close.max()), 2),
            "Retorno Total (%)": round(float((end_price / start_price - 1) * 100), 2),
            "Volatilidade Anual (%)": round(float(returns.std() * np.sqrt(252) * 100), 2),
            "Volume Médio Diário": int(volume.mean()),
        })

    return pd.DataFrame(rows).set_index("Ação")
