import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

st.set_page_config(layout="wide", page_title="AI Paper Trading Coach")

if "balance" not in st.session_state:
    st.session_state.balance = 10000.0
    st.session_state.step = 30
    st.session_state.position = None
    st.session_state.entry_price = 0.0
    st.session_state.messages = [{
        "role": "assistant",
        "content": (
            "Ready to practice! Look at the candles and tell me your plan"
            " before entering."
        ),
    }]


@st.cache_data
def load_data():
    data = yf.download("AAPL", period="1y", interval="1d", progress=False)
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    return data


df = load_data()
visible_df = df.iloc[: st.session_state.step]
current_price = float(visible_df["Close"].iloc[-1])

chart_col, chat_col = st.columns([2, 1])

with chart_col:
    st.title("📈 AI Paper-Trading Simulator")
    st.metric("Virtual Balance", f"${st.session_state.balance:,.2f}")

    fig = go.Figure(
        data=[
            go.Candlestick(
                x=visible_df.index,
                open=visible_df["Open"],
                high=visible_df["High"],
                low=visible_df["Low"],
                close=visible_df["Close"],
            )
        ]
    )
    fig.update_layout(xaxis_rangeslider_visible=False, height=450)
    st.plotly_chart(fig, use_container_width=True)

    c1, c2, c3, c4 = st.columns(4)
    if c1.button("Go Long") and not st.session_state.position:
        st.session_state.position = "LONG"
        st.session_state.entry_price = current_price
        st.rerun()
    if c2.button("Go Short") and not st.session_state.position:
        st.session_state.position = "SHORT"
        st.session_state.entry_price = current_price
        st.rerun()
    if c3.button("Close / Cover") and st.session_state.position:
        diff = current_price - st.session_state.entry_price
        pnl = diff * 10 if st.session_state.position == "LONG" else -diff * 10
        st.session_state.balance += pnl
        st.session_state.position = None
        st.session_state.messages.append({
            "role": "assistant",
            "content": (
                f"Trade closed! P&L: ${pnl:+.2f}. Why did you exit at"
                f" ${current_price:.2f}?"
            ),
        })
        st.rerun()
    if c4.button("Next Candle ➡️") and st.session_state.step < len(df) - 1:
        st.session_state.step += 1
        st.rerun()

with chat_col:
    st.subheader("🤖 AI Trading Coach")
    for msg in st.session_state.messages:
        st.chat_message(msg["role"]).write(msg["content"])

    if prompt := st.chat_input("Ask your AI coach about this chart..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        reply = (
            f"Current price is ${current_price:.2f}. Check where your"
            " stop-loss would sit before sizing your trade!"
        )
        st.session_state.messages.append(
            {"role": "assistant", "content": reply}
        )
        st.rerun()
