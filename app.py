import streamlit as st
import portfolio as tracker
import pandas as pd

st.set_page_config(
    page_title="Stock Portfolio Tracker",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Stock Portfolio Tracker")
st.caption("Track your investments and portfolio performance")

# Load saved portfolio
tracker.portfolio.clear()
tracker.load_portfolio()

portfolio = tracker.portfolio

# Calculate totals
total_investment = sum(
    details["buy_price"] * details["quantity"]
    for details in portfolio.values()
)

total_market_value = sum(
    details["current_price"] * details["quantity"]
    for details in portfolio.values()
)

total_profit = total_market_value - total_investment

total_return = (
    (total_profit / total_investment) * 100
    if total_investment > 0
    else 0
)

# Dashboard metrics
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Investment", f"${total_investment:,.2f}")
col2.metric("Market Value", f"${total_market_value:,.2f}")
col3.metric("Profit / Loss", f"${total_profit:,.2f}")
col4.metric("Overall Return", f"{total_return:.2f}%")

st.divider()
st.subheader("➕ Add a Stock")

with st.form("add_stock_form"):
    ticker_input = st.text_input("Stock Ticker (e.g. MSFT)")

    buy_price = st.number_input(
        "Buying Price",
        min_value=0.01,
        step=1.0
    )

    quantity = st.number_input(
        "Quantity",
        min_value=1,
        step=1
    )

    submitted = st.form_submit_button("Add Stock")

if submitted:
    ticker = ticker_input.strip().upper()
    valid_tickers = tracker.load_tickers()

    if not ticker:
        st.error("Please enter a stock ticker.")

    elif ticker not in valid_tickers:
        st.error("Invalid ticker. Please enter a valid S&P 500 ticker.")

    elif ticker in portfolio:
        st.warning("This stock is already in your portfolio.")

    else:
        portfolio[ticker] = {
            "buy_price": buy_price,
            "quantity": quantity,
            "current_price": buy_price
        }

        tracker.save_portfolio()
        st.success(f"{ticker} added successfully!")
        st.rerun()

st.divider()
st.subheader("🔄 Update Stock Prices")

if st.button("Refresh Prices"):
    with st.spinner("Fetching latest stock prices..."):
        updated = 0

        for ticker in portfolio:
            try:
                stock = tracker.yf.Ticker(ticker)
                history = stock.history(period="5d")

                if not history.empty:
                    latest_price = history["Close"].dropna().iloc[-1]

                    portfolio[ticker]["current_price"] = float(latest_price)
                    updated += 1

            except Exception as error:
                st.warning(f"Could not update {ticker}: {error}")

        tracker.save_portfolio()

    st.success(f"Updated prices for {updated} stock(s)!")
    st.rerun()

st.divider()
st.subheader("🗑️ Remove a Stock")

if portfolio:
    stock_to_remove = st.selectbox(
        "Choose a stock to remove",
        list(portfolio.keys())
    )

    if st.button("Remove Stock"):
        del portfolio[stock_to_remove]

        tracker.save_portfolio()

        st.success(f"{stock_to_remove} removed successfully!")
        st.rerun()

else:
    st.info("No stocks available to remove.")

st.divider()

st.subheader("My Holdings")

if portfolio:
    rows = []

    for ticker, details in portfolio.items():
        investment = details["buy_price"] * details["quantity"]
        market_value = details["current_price"] * details["quantity"]
        profit = market_value - investment

        rows.append({
            "Ticker": ticker,
            "Buy Price": details["buy_price"],
            "Quantity": details["quantity"],
            "Current Price": details["current_price"],
            "Investment": investment,
            "Market Value": market_value,
            "Profit / Loss": profit
        })

    df = pd.DataFrame(rows)

    st.dataframe(
        df.style.map(
            lambda value: (
                "color: green; font-weight: bold" if value > 0
                else "color: red; font-weight: bold" if value < 0
                else "color: orange; font-weight: bold"
            ),
            subset=["Profit / Loss"]
        ),
        use_container_width=True
    )

    st.subheader("📊 Portfolio Performance")

    chart_data = df.set_index("Ticker")[["Investment", "Market Value"]]

    st.bar_chart(chart_data)
    st.subheader("🥧 Investment Distribution")

    st.write("Each stock's share of your total investment")

    st.plotly_chart(
        __import__("plotly.express").express.pie(
            df,
            names="Ticker",
            values="Investment",
            title="Investment by Stock"
        ),
        use_container_width=True
    )

    

    csv_data = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Portfolio Report",
        data=csv_data,
        file_name="portfolio_report.csv",
        mime="text/csv"
    )
else:
    st.info("Your portfolio is empty. Add a stock to get started.")