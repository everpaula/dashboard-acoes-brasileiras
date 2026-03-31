import streamlit as st
import pandas as pd
from datetime import date

from data_loader import (
    TICKERS, COLORS, START_DATE, END_DATE,
    fetch_stock_data, compute_normalized, compute_daily_returns,
    compute_cumulative_returns, compute_summary_stats,
)
from charts import (
    fig_price_history, fig_normalized_performance, fig_cumulative_returns,
    fig_volume, fig_daily_returns_histogram, fig_volatility_rolling,
    fig_correlation_heatmap, fig_candlestick, fig_price_with_ma,
)

# --- Configuração da página ---
st.set_page_config(
    page_title="Ações Brasileiras 2025",
    page_icon="📈",
    layout="wide",
)

st.title("📈 Desempenho de Ações Brasileiras — 2025")
st.caption("Petrobras · Itaú · Vale | Dados via Yahoo Finance")

# --- Sidebar ---
st.sidebar.header("Filtros")

all_names = list(TICKERS.values())
selected = st.sidebar.multiselect(
    "Ações",
    options=all_names,
    default=all_names,
)

date_range = st.sidebar.date_input(
    "Período",
    value=(date(2025, 1, 1), date(2025, 12, 31)),
    min_value=date(2025, 1, 1),
    max_value=date(2025, 12, 31),
)

ma_window = st.sidebar.selectbox(
    "Média Móvel (dias)",
    options=[20, 50, 100],
    index=0,
)

# Validar seleção de datas
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_str = date_range[0].strftime("%Y-%m-%d")
    end_str = date_range[1].strftime("%Y-%m-%d")
else:
    start_str = START_DATE
    end_str = END_DATE

# --- Carregar dados ---
if not selected:
    st.warning("Selecione pelo menos uma ação no menu lateral.")
    st.stop()

with st.spinner("Carregando dados das ações..."):
    # Filtrar tickers selecionados
    selected_tickers = {k: v for k, v in TICKERS.items() if v in selected}
    data = fetch_stock_data(selected_tickers, start=start_str, end=end_str)

if not data:
    st.error("Não foi possível carregar dados. Verifique sua conexão com a internet.")
    st.stop()

# --- KPIs ---
cols = st.columns(len(data))
for i, (name, df) in enumerate(data.items()):
    close = df["Close"].dropna()
    if len(close) < 2:
        continue
    current = float(close.iloc[-1])
    first = float(close.iloc[0])
    delta_pct = ((current / first) - 1) * 100
    with cols[i]:
        st.metric(
            label=name,
            value=f"R$ {current:.2f}",
            delta=f"{delta_pct:+.2f}%",
        )

st.divider()

# --- Abas ---
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Visão Geral",
    "🔍 Análise Individual",
    "⚖️ Comparação",
    "⚠️ Risco",
])

# =====================
# Tab 1 - Visão Geral
# =====================
with tab1:
    st.subheader("Resumo Estatístico")
    summary = compute_summary_stats(data)
    st.dataframe(summary, use_container_width=True)

    st.subheader("Performance Normalizada (Base 100)")
    normalized = compute_normalized(data)
    if not normalized.empty:
        st.plotly_chart(fig_normalized_performance(normalized), use_container_width=True)

    st.subheader("Retorno Acumulado (%)")
    cum_ret = compute_cumulative_returns(data)
    if not cum_ret.empty:
        st.plotly_chart(fig_cumulative_returns(cum_ret), use_container_width=True)

# =============================
# Tab 2 - Análise Individual
# =============================
with tab2:
    stock_choice = st.selectbox("Selecione a ação:", list(data.keys()))

    if stock_choice and stock_choice in data:
        df_stock = data[stock_choice]

        st.subheader(f"Candlestick — {stock_choice}")
        st.plotly_chart(fig_candlestick(df_stock, stock_choice), use_container_width=True)

        st.subheader(f"Preço com Média Móvel — {stock_choice}")
        st.plotly_chart(fig_price_with_ma(df_stock, stock_choice, ma_window), use_container_width=True)

        st.subheader(f"Distribuição de Retornos Diários — {stock_choice}")
        single_returns = df_stock["Close"].pct_change().dropna()
        single_df = pd.DataFrame({stock_choice: single_returns})
        st.plotly_chart(fig_daily_returns_histogram(single_df), use_container_width=True)

# =======================
# Tab 3 - Comparação
# =======================
with tab3:
    st.subheader("Preço de Fechamento")
    st.plotly_chart(fig_price_history(data, selected), use_container_width=True)

    st.subheader("Volume de Negociação")
    st.plotly_chart(fig_volume(data, selected), use_container_width=True)

# ================
# Tab 4 - Risco
# ================
with tab4:
    daily_ret = compute_daily_returns(data)

    if not daily_ret.empty:
        st.subheader("Volatilidade Rolling (21 dias, anualizada)")
        st.plotly_chart(fig_volatility_rolling(daily_ret), use_container_width=True)

        col_left, col_right = st.columns(2)
        with col_left:
            st.subheader("Correlação entre Ações")
            if len(data) > 1:
                st.plotly_chart(fig_correlation_heatmap(daily_ret), use_container_width=True)
            else:
                st.info("Selecione ao menos 2 ações para ver a correlação.")

        with col_right:
            st.subheader("Distribuição de Retornos Diários")
            st.plotly_chart(fig_daily_returns_histogram(daily_ret), use_container_width=True)
