import streamlit as st
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ===== PAGE SETUP =====
st.set_page_config(page_title="Stock Research Dashboard", layout="wide", page_icon="📈")

# ===== CUSTOM STYLING =====
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .block-container { padding-top: 2rem; }
    h1 { color: #00d4aa; font-size: 2.5rem !important; }
    h2 { color: #ffffff; border-bottom: 2px solid #00d4aa; padding-bottom: 5px; }
    .stAlert { border-radius: 10px; }
    
    /* TABLE STYLING */
    [data-testid="stDataFrame"] {
        font-size: 18px !important;
    }
    [data-testid="stDataFrame"] table {
        font-size: 18px !important;
    }
    [data-testid="stDataFrame"] td {
        font-size: 18px !important;
        padding: 12px 16px !important;
    }
    [data-testid="stDataFrame"] th {
        font-size: 16px !important;
        padding: 12px 16px !important;
        background-color: #1a1a2e !important;
        color: #00d4aa !important;
    }
    [data-testid="stDataFrame"] tr:hover {
        background-color: #1a1a2e !important;
    }
    </style>
""", unsafe_allow_html=True)

# ===== SIDEBAR =====
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/stock-market.png", width=80)
    st.title("⚙️ Settings")
    st.markdown("---")

    tickers_input = st.text_input(
        "🔍 Enter Stock Tickers",
        value="AAPL, MSFT, GOOGL",
        help="Separate tickers with commas. For Indian stocks add .NS e.g. RELIANCE.NS"
    )

    period = st.selectbox(
        "📅 Time Period",
        ["1mo", "3mo", "6mo", "1y", "2y"],
        index=1
    )

    st.markdown("---")
    st.markdown("### 💡 Tips")
    st.info("🇮🇳 Indian stocks: add .NS\nExample: RELIANCE.NS, TCS.NS")
    st.markdown("---")
    st.caption("Built with Python & Streamlit")

tickers = [t.strip().upper() for t in tickers_input.split(",")]

# ===== HEADER =====
st.title("📈 Stock Research Dashboard")
st.markdown("##### Real-time financial analysis — like a professional analyst")
st.markdown("---")

# ===== FETCH PRICE DATA =====
with st.spinner("⏳ Fetching live market data..."):
    close_prices = {}
    for ticker in tickers:
        try:
            data = yf.Ticker(ticker).history(period=period)
            if not data.empty:
                close_prices[ticker] = data["Close"]
            else:
                st.warning(f"⚠️ No data found for {ticker} — skipping!")
        except Exception as e:
            st.warning(f"⚠️ Could not fetch {ticker}: {e}")

if not close_prices:
    st.error("❌ No data loaded. Please check your tickers and try again!")
    st.stop()

df = pd.DataFrame(close_prices).dropna()

# ===== QUICK STATS ROW =====
st.subheader("📊 Quick Stats")
cols = st.columns(len(tickers))
for i, ticker in enumerate(close_prices.keys()):
    with cols[i]:
        latest = df[ticker].iloc[-1]
        prev = df[ticker].iloc[-2]
        change = ((latest - prev) / prev) * 100
        arrow = "🟢" if change > 0 else "🔴"
        st.metric(
            label=f"{arrow} {ticker}",
            value=f"${latest:.2f}",
            delta=f"{change:.2f}% today"
        )

st.markdown("---")

# ===== SECTION 1: PRICE CHART =====
st.subheader("📈 Normalised Price Performance")
normalised = (df / df.iloc[0]) * 100
fig1, ax1 = plt.subplots(figsize=(12, 5))
fig1.patch.set_facecolor('#0e1117')
ax1.set_facecolor('#0e1117')
normalised.plot(ax=ax1, linewidth=2)
ax1.set_ylabel("Growth (Base 100)", color='white')
ax1.set_xlabel("Date", color='white')
ax1.tick_params(colors='white')
ax1.grid(True, alpha=0.2)
ax1.spines['bottom'].set_color('#444')
ax1.spines['left'].set_color('#444')
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)
ax1.legend(facecolor='#1a1a2e', labelcolor='white')
st.pyplot(fig1)

st.markdown("---")

# ===== SECTION 2: FINANCIAL RATIOS =====
st.subheader("💼 Financial Ratios")
with st.spinner("Fetching financial ratios..."):
    ratios = []
    for ticker in tickers:
        try:
            info = yf.Ticker(ticker).info
            ratios.append({
                "🏢 Company": ticker,
                "📊 P/E Ratio": round(info.get("trailingPE") or 0, 2),
                "💰 Profit Margin %": round((info.get("profitMargins") or 0) * 100, 2),
                "🏦 Market Cap ($)": f"${info.get('marketCap', 0):,}",
                "📅 52W High": f"${info.get('fiftyTwoWeekHigh', 0):.2f}",
                "📅 52W Low": f"${info.get('fiftyTwoWeekLow', 0):.2f}"
            })
        except:
            st.warning(f"⚠️ Could not fetch ratios for {ticker}")

ratios_df = pd.DataFrame(ratios)
st.dataframe(
    ratios_df, 
    use_container_width=True, 
    hide_index=True,
    column_config={
        "🏢 Company": st.column_config.TextColumn(width="small"),
        "📊 P/E Ratio": st.column_config.NumberColumn(width="small"),
        "💰 Profit Margin %": st.column_config.NumberColumn(width="small"),
        "🏦 Market Cap ($)": st.column_config.TextColumn(width="medium"),
        "📅 52W High": st.column_config.TextColumn(width="small"),
        "📅 52W Low": st.column_config.TextColumn(width="small"),
    },
    height=150
)

st.markdown("---")

# ===== SECTION 3 & 4: SIDE BY SIDE =====
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("📉 Volatility (Risk)")
    returns_df = df.pct_change() * 100
    volatility = returns_df.std().round(2).sort_values(ascending=False)
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    fig2.patch.set_facecolor('#0e1117')
    ax2.set_facecolor('#0e1117')
    colors = ['#ff4b4b', '#ff8c00', '#ffd700', '#00d4aa', '#4169e1']
    volatility.plot(kind="bar", ax=ax2, color=colors[:len(volatility)])
    ax2.set_ylabel("Standard Deviation (%)", color='white')
    ax2.tick_params(colors='white')
    ax2.grid(axis="y", alpha=0.2)
    ax2.spines['bottom'].set_color('#444')
    ax2.spines['left'].set_color('#444')
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    plt.xticks(rotation=0)
    st.pyplot(fig2)

with col_right:
    st.subheader("🔥 Correlation Heatmap")
    correlation = returns_df.corr().round(2)
    fig3, ax3 = plt.subplots(figsize=(6, 4))
    fig3.patch.set_facecolor('#0e1117')
    ax3.set_facecolor('#0e1117')
    sns.heatmap(correlation, annot=True, cmap="RdYlGn",
                vmin=-1, vmax=1, linewidths=0.5, ax=ax3,
                annot_kws={"size": 12})
    ax3.tick_params(colors='white')
    st.pyplot(fig3)

st.markdown("---")
st.success("✅ Dashboard loaded! Change stocks or time period in the sidebar ☝️")