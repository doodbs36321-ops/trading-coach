import streamlit as st
import yfinance as yf
import plotly.graph_objects as go

st.set_page_config(layout="wide", page_title="AI Paper Trading Coach")

if "balance" not in st.session_state:
    st.session_state.balance = 10000.0
    st.session_state.step = 30
    st.session_state.position = None
    st.session_state.entry_price = 0.0
    st.session_state.messages = [{"role": "assistant", "content": "Ready to practice! Look at the candles and tell me your plan before entering."}]

@st.cache_data
def load_data():
    return yf.download("AAPL", period="1y", interval="1d")

df = load_data()
visible_df = df.iloc[:st.session_state.step]
current_price = float(visible_df["Close"].iloc[-1])

chart_col, chat_col = st.columns([2, 1])

with chart_col:
    st.title("📈 AI Paper-Trading Simulator")
    st.metric("Virtual Balance", f"${st.session_state.balance:,.2f}")
    fig = go.Figure(data=[go.Candlestick(
        x=visible_df.index,
        open=visible_df["Open"].squeeze(),
        high=visible_df["High"].squeeze(),
        low=visible_df["Low"].squeeze(),
        close=visible_df["Close"].squeeze()
    )])
    fig.update_layout(xaxis_rangeslider_visible=False, height=450)
    st.plotly_chart(fig, use_container_width=True)

    c1, c2, c3, c4 = st.columns(4)
    if c1.button("Go Long") and not st.session_state.position:
        st.session_state.position = "LONG"
        st.session_state.entry_price = current_price
    if c2.button("Go Short") and not st.session_state.position:
        st.session_state.position = "SHORT"
        st.session_state.entry_price = current_price
    if c3.button("Close / Cover") and st.session_state.position:
        diff = current_price - st.session_state.entry_price
        pnl = diff * 10 if st.session_state.position == "LONG" else -diff * 10
        st.session_state.balance += pnl
        st.session_state.position = None
        st.session_state.messages.append({"role": "assistant", "content": f"Trade closed! P&L: ${pnl:+.2f}. Why did you exit at ${current_price:.2f}?"})
    if c4.button("Next Candle ➡️") and st.session_state.step < len(df) - 1:
        st.session_state.step += 1
        st.rerun()

with chat_col:
    st.subheader("🤖 AI Trading Coach")
    for msg in st.session_state.messages:
        st.chat_message(msg["role"]).write(msg["content"])
    if prompt := st.chat_input("Ask your AI coach about this chart..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        reply = f"Current price is ${current_price:.2f}. Check where your stop-loss would sit before sizing your trade!"
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.rerun()
