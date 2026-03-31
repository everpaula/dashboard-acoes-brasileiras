import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from data_loader import COLORS

TEMPLATE = "plotly_white"


def _get_color(name):
    return COLORS.get(name, "#888888")


def fig_price_history(data, selected):
    """Gráfico de linhas com preço de fechamento ao longo do tempo."""
    fig = go.Figure()
    for name in selected:
        if name not in data:
            continue
        df = data[name]
        fig.add_trace(go.Scatter(
            x=df.index, y=df["Close"],
            name=name, mode="lines",
            line=dict(color=_get_color(name), width=2),
        ))
    fig.update_layout(
        title="Preço de Fechamento (R$)",
        xaxis_title="Data", yaxis_title="Preço (R$)",
        template=TEMPLATE, hovermode="x unified",
        xaxis=dict(rangeslider=dict(visible=True)),
    )
    return fig


def fig_normalized_performance(normalized_df):
    """Gráfico de performance normalizada (base 100)."""
    fig = go.Figure()
    for col in normalized_df.columns:
        fig.add_trace(go.Scatter(
            x=normalized_df.index, y=normalized_df[col],
            name=col, mode="lines",
            line=dict(color=_get_color(col), width=2),
        ))
    fig.update_layout(
        title="Performance Normalizada (Base 100)",
        xaxis_title="Data", yaxis_title="Valor (Base 100)",
        template=TEMPLATE, hovermode="x unified",
    )
    fig.add_hline(y=100, line_dash="dash", line_color="gray", opacity=0.5)
    return fig


def fig_cumulative_returns(cum_returns_df):
    """Gráfico de retorno acumulado em percentual."""
    fig = go.Figure()
    for col in cum_returns_df.columns:
        fig.add_trace(go.Scatter(
            x=cum_returns_df.index, y=cum_returns_df[col],
            name=col, mode="lines",
            line=dict(color=_get_color(col), width=2),
        ))
    fig.update_layout(
        title="Retorno Acumulado (%)",
        xaxis_title="Data", yaxis_title="Retorno (%)",
        template=TEMPLATE, hovermode="x unified",
    )
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
    return fig


def fig_volume(data, selected):
    """Gráfico de barras com volume de negociação."""
    fig = go.Figure()
    for name in selected:
        if name not in data:
            continue
        df = data[name]
        fig.add_trace(go.Bar(
            x=df.index, y=df["Volume"],
            name=name, marker_color=_get_color(name),
            opacity=0.7,
        ))
    fig.update_layout(
        title="Volume de Negociação",
        xaxis_title="Data", yaxis_title="Volume",
        template=TEMPLATE, barmode="group",
        hovermode="x unified",
    )
    return fig


def fig_daily_returns_histogram(daily_returns_df):
    """Histograma sobreposto de retornos diários."""
    fig = go.Figure()
    for col in daily_returns_df.columns:
        fig.add_trace(go.Histogram(
            x=daily_returns_df[col] * 100,
            name=col, marker_color=_get_color(col),
            opacity=0.6, nbinsx=50,
        ))
    fig.update_layout(
        title="Distribuição de Retornos Diários (%)",
        xaxis_title="Retorno Diário (%)", yaxis_title="Frequência",
        template=TEMPLATE, barmode="overlay",
    )
    return fig


def fig_volatility_rolling(daily_returns_df, window=21):
    """Gráfico de volatilidade rolling anualizada."""
    fig = go.Figure()
    for col in daily_returns_df.columns:
        rolling_vol = daily_returns_df[col].rolling(window=window).std() * np.sqrt(252) * 100
        fig.add_trace(go.Scatter(
            x=rolling_vol.index, y=rolling_vol,
            name=col, mode="lines",
            line=dict(color=_get_color(col), width=2),
        ))
    fig.update_layout(
        title=f"Volatilidade Rolling {window} Dias (Anualizada %)",
        xaxis_title="Data", yaxis_title="Volatilidade (%)",
        template=TEMPLATE, hovermode="x unified",
    )
    return fig


def fig_correlation_heatmap(daily_returns_df):
    """Heatmap de correlação entre retornos diários."""
    corr = daily_returns_df.corr()
    fig = go.Figure(data=go.Heatmap(
        z=corr.values,
        x=corr.columns.tolist(),
        y=corr.index.tolist(),
        colorscale="RdBu_r",
        zmin=-1, zmax=1,
        text=np.round(corr.values, 2),
        texttemplate="%{text}",
        textfont=dict(size=14),
    ))
    fig.update_layout(
        title="Correlação entre Retornos Diários",
        template=TEMPLATE,
        width=500, height=500,
    )
    return fig


def fig_candlestick(df, ticker_name):
    """Gráfico candlestick com volume para uma ação individual."""
    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.7, 0.3],
        subplot_titles=[f"{ticker_name} - Candlestick", "Volume"],
    )

    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df["Open"], high=df["High"],
        low=df["Low"], close=df["Close"],
        name=ticker_name,
        increasing_line_color=_get_color(ticker_name),
        decreasing_line_color="#EF553B",
    ), row=1, col=1)

    fig.add_trace(go.Bar(
        x=df.index, y=df["Volume"],
        name="Volume",
        marker_color=_get_color(ticker_name),
        opacity=0.5,
    ), row=2, col=1)

    fig.update_layout(
        template=TEMPLATE,
        xaxis_rangeslider_visible=False,
        showlegend=False,
        height=600,
    )
    return fig


def fig_price_with_ma(df, ticker_name, ma_window=20):
    """Gráfico de preço com média móvel."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df.index, y=df["Close"],
        name="Fechamento", mode="lines",
        line=dict(color=_get_color(ticker_name), width=2),
    ))
    ma = df["Close"].rolling(window=ma_window).mean()
    fig.add_trace(go.Scatter(
        x=ma.index, y=ma,
        name=f"MM {ma_window} dias", mode="lines",
        line=dict(color="#FF6B6B", width=1.5, dash="dash"),
    ))
    fig.update_layout(
        title=f"{ticker_name} - Preço de Fechamento com Média Móvel ({ma_window} dias)",
        xaxis_title="Data", yaxis_title="Preço (R$)",
        template=TEMPLATE, hovermode="x unified",
    )
    return fig
