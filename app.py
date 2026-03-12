import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh
from utils.data_loader import load_stock_data
from models.predictor import predict_stock


import streamlit as st



# Auto refresh every 60 second
st_autorefresh(interval=60000, key="refresh")
# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="AI Stock Dashboard", layout="wide")
def load_css():
    with open("styles.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()
st.title("📈 AI Stock Market Dashboard")
st.caption("AI Powered Stock Analysis & Prediction")


# ---------------- SIDEBAR ----------------
st.sidebar.title("📊 Dashboard Controls")

ticker = st.sidebar.selectbox(
    "Select Company",
    [
        "AAPL",
        "MSFT",
        "GOOGL",
        "AMZN",
        "META",
        "TSLA",
        "NVDA",
        "NFLX",
        "AMD",
        "INTC"
    ]
)

period = st.sidebar.selectbox(
    "Select Time Period",
    ["1mo","3mo","6mo","1y","2y","5y"]
)


show_ma = st.sidebar.checkbox("Show Moving Averages", True)
show_rsi = st.sidebar.checkbox("Show RSI Indicator", True)
show_volume = st.sidebar.checkbox("Show Volume", True)

if st.sidebar.button("Refresh Data"):
    st.rerun()


# ---------------- LOAD DATA ----------------
data = load_stock_data(ticker, period)

if data is None or data.empty:
    st.error("No data found for this ticker.")
    st.stop()


# ---------------- INDICATORS ----------------

# Moving averages

# Moving averages
data["MA50"] = data["Close"].rolling(window=50).mean()
data["MA200"] = data["Close"].rolling(window=200).mean()

# RSI calculation
delta = data["Close"].diff()

gain = delta.clip(lower=0)
loss = -delta.clip(upper=0)

avg_gain = gain.rolling(window=14).mean()
avg_loss = loss.rolling(window=14).mean()

rs = avg_gain / avg_loss
data["RSI"] = 100 - (100 / (1 + rs))

# Only remove rows where Close is missing
data = data.dropna(subset=["Close"])

# ---------------- LATEST VALUES ----------------
current_price = float(data["Close"].iloc[-1])
previous_price = float(data["Close"].iloc[-2])

ma50 = float(data["MA50"].iloc[-1])
ma200 = float(data["MA200"].iloc[-1])
rsi = float(data["RSI"].iloc[-1])

price_change = current_price - previous_price



# ---------------- TREND ----------------
st.write("Current Price:", current_price)
st.write("MA50:", ma50)
st.write("MA200:", ma200)
if pd.isna(ma200):
    # for short periods
    trend = "📈 Bullish" if current_price > ma50 else "📉 Bearish"

else:
    # for long periods
    if ma50 > ma200 and current_price > ma50:
        trend = "📈 Strong Bullish"

    elif ma50 > ma200:
        trend = "📈 Bullish"

    elif ma50 < ma200 and current_price < ma50:
        trend = "📉 Strong Bearish"

    else:
        trend = "📉 Bearish"


# ---------------- AI PREDICTION ----------------
future_prices = predict_stock(data.copy())
predicted_price = future_prices[0]

# ---------------- SIGNAL ----------------
if predicted_price > current_price and rsi < 70:
    signal = "🟢 BUY"
elif predicted_price < current_price and rsi > 30:
    signal = "🔴 SELL"
else:
    signal = "🟡 HOLD"


# ---------------- METRICS ----------------

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card price-card">
        💰 Current Price <br>
        ${current_price:.2f}
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card ma-card">
        📉 MA50 <br>
        ${ma50:.2f}
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card rsi-card">
        ⚡ RSI <br>
        {rsi:.2f}
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="metric-card trend-card">
        📊 Trend <br>
        {trend}
    </div>
    """, unsafe_allow_html=True)
# ---------------- PRICE CHART ----------------
price_chart = go.Figure()

price_chart.add_trace(go.Scatter(
    x=data.index,
    y=data["Close"],
    name="Price",
    line=dict(color="cyan")
))

if show_ma:
    price_chart.add_trace(go.Scatter(
        x=data.index,
        y=data["MA50"],
        name="MA50",
        line=dict(color="orange")
    ))

    price_chart.add_trace(go.Scatter(
        x=data.index,
        y=data["MA200"],
        name="MA200",
        line=dict(color="pink")
    ))

price_chart.update_layout(
    height=500,
    template="plotly_white"
)


# ---------------- CANDLESTICK ----------------
candle_chart = go.Figure(data=[go.Candlestick(
    x=data.index,
    open=data["Open"],
    high=data["High"],
    low=data["Low"],
    close=data["Close"]
)])

candle_chart.update_layout(
    template="plotly_white",
    height=500
)


# ---------------- VOLUME ----------------
volume_chart = go.Figure()

volume_chart.add_trace(go.Bar(
    x=data.index,
    y=data["Volume"],
    name="Volume"
))

volume_chart.update_layout(template="plotly_white")


# ---------------- RSI ----------------
rsi_chart = go.Figure()

rsi_chart.add_trace(go.Scatter(
    x=data.index,
    y=data["RSI"],
    name="RSI"
))

rsi_chart.add_hline(y=70)
rsi_chart.add_hline(y=30)

rsi_chart.update_layout(template="plotly_dark")


# ---------------- TABS ----------------
tab1, tab2, tab3 = st.tabs([
    "📊 Overview",
    "📈 Technical Indicators",
    "🤖 AI Prediction"
])


# ---------------- TAB 1 ----------------
with tab1:

    st.subheader("📊 Price Chart")
    st.plotly_chart(price_chart, use_container_width=True)

    st.subheader("🕯 Candlestick Chart")
    st.plotly_chart(candle_chart, use_container_width=True)

    if show_volume:
        st.subheader("Volume")
        st.plotly_chart(volume_chart, use_container_width=True)


# ---------------- TAB 2 ----------------
with tab2:

    if show_rsi:
        st.subheader("RSI Indicator")
        st.plotly_chart(rsi_chart, use_container_width=True)

    st.subheader("Raw Data")
    st.dataframe(data.tail(50))


# ---------------- TAB 3 ----------------
with tab3:

    st.subheader("🤖 AI Prediction")

    st.metric("Predicted Next Price", f"${predicted_price:.2f}")

    st.subheader("Trading Signal")
    st.write(signal)
st.subheader("📊 AI Future Price Prediction")

import pandas as pd

# create next 7 future dates
last_date = data.index[-1]
future_dates = pd.date_range(start=last_date, periods=len(future_prices)+1, freq="B")[1:]

pred_chart = go.Figure()

# past prices
pred_chart.add_trace(go.Scatter(
    x=data.index[-60:],
    y=data["Close"].tail(60),
    name="Recent Price"
))

# predicted prices
pred_chart.add_trace(go.Scatter(
    x=future_dates,
    y=future_prices,
    name="AI Prediction",
    line=dict(dash="dash")
))

pred_chart.update_layout(
    template="plotly_dark",
    height=500
)

st.plotly_chart(pred_chart, use_container_width=True)

# ---------------- DOWNLOAD DATA ----------------
st.download_button(
    label="Download Data CSV",
    data=data.to_csv(),
    file_name="stock_data.csv",
    mime="text/csv"
)