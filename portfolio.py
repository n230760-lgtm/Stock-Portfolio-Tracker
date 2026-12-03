from pathlib import Path
import csv
import yfinance as yf
# Load S&P 500 ticker symbols from the provided dataset
def load_tickers():
    tickers = set()

    with open("constituents.csv", "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            ticker = row["Symbol"].strip().upper()
            tickers.add(ticker)

    return tickers


sp500_tickers = load_tickers()

portfolio = {}

def save_portfolio():
    file_path = Path(__file__).resolve().parent / "portfolio_data.csv"

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Ticker",
            "Buy Price",
            "Quantity",
            "Current Price"
        ])

        for ticker, details in portfolio.items():
            writer.writerow([
                ticker,
                details["buy_price"],
                details["quantity"],
                details["current_price"]
            ])
    

    print("Portfolio saved successfully!")
    print("File location:", file_path)


def load_portfolio():
    try:
        with open("portfolio_data.csv", "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                ticker = row["Ticker"]

                portfolio[ticker] = {
                    "buy_price": float(row["Buy Price"]),
                    "quantity": int(row["Quantity"]),
                    "current_price": float(row["Current Price"])
                }

        print("Saved portfolio loaded successfully!")

    except FileNotFoundError:
        print("No saved portfolio found. Starting a new portfolio.")

def add_stock():
    ticker = input("Enter S&P 500 ticker: ").strip().upper()

    if ticker not in sp500_tickers:
        print("Invalid ticker! Not found in S&P 500 dataset.")
        return

    if ticker in portfolio:
        print("Stock already exists in your portfolio!")
        return

    try:
        buy_price = float(input("Enter buying price: "))
        quantity = int(input("Enter quantity: "))

        if buy_price <= 0 or quantity <= 0:
            print("Price and quantity must be positive!")
            return

    except ValueError:
        print("Invalid input! Enter numbers only.")
        return

    portfolio[ticker] = {
        "buy_price": buy_price,
        "quantity": quantity,
        "current_price": buy_price
    }
    save_portfolio()
    print("Stock added successfully!")
def display_portfolio():
    if not portfolio:
        print("Your portfolio is empty!")
        return

    print("\n===== MY PORTFOLIO =====")

    for ticker, details in portfolio.items():
        print("\nStock:", ticker)
        print("Buy Price:", details["buy_price"])
        print("Quantity:", details["quantity"])
        print("Current Price:", details["current_price"])

def update_stock():
    ticker = input("Enter ticker to update: ").strip().upper()

    if ticker not in portfolio:
        print("Stock not found in your portfolio!")
        return

    try:
        stock = yf.Ticker(ticker)
        price_data = stock.history(period="5d")

        if price_data.empty:
            print("Price data unavailable!")
            return

        latest_price = price_data["Close"].dropna().iloc[-1]

        portfolio[ticker]["current_price"] = float(latest_price)
        save_portfolio()
        print("Current price updated successfully!")
        print("Latest available price:", round(latest_price, 2))

    except Exception as error:
        print("Unable to fetch stock price:", error)

    

def portfolio_summary():
    if not portfolio:
        print("Your portfolio is empty!")
        return

    total_investment = 0
    total_market_value = 0

    print("\n===== PORTFOLIO PERFORMANCE =====")

    for ticker, details in portfolio.items():
        buy_price = details["buy_price"]
        quantity = details["quantity"]
        current_price = details["current_price"]

        investment = buy_price * quantity
        market_value = current_price * quantity

        profit_loss = market_value - investment
        return_percentage = (profit_loss / investment) * 100

        total_investment += investment
        total_market_value += market_value

        print("\nStock:", ticker)
        print("Investment:", round(investment, 2))
        print("Market Value:", round(market_value, 2))
        print("Profit/Loss:", round(profit_loss, 2))
        print("Return:", round(return_percentage, 2), "%")

    total_profit_loss = total_market_value - total_investment
    total_return = (total_profit_loss / total_investment) * 100

    print("\n===== TOTAL PORTFOLIO =====")
    print("Total Investment:", round(total_investment, 2))
    print("Total Market Value:", round(total_market_value, 2))
    print("Total Profit/Loss:", round(total_profit_loss, 2))
    print("Overall Return:", round(total_return, 2), "%")

def export_csv():
    if not portfolio:
        print("Your portfolio is empty!")
        return

    with open("portfolio_summary.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Ticker",
            "Buy Price",
            "Quantity",
            "Current Price",
            "Investment",
            "Market Value",
            "Profit/Loss",
            "Return %"
        ])

        total_investment = 0
        total_market_value = 0

        for ticker, details in portfolio.items():
            buy_price = details["buy_price"]
            quantity = details["quantity"]
            current_price = details["current_price"]

            investment = buy_price * quantity
            market_value = current_price * quantity
            profit_loss = market_value - investment
            return_percentage = (profit_loss / investment) * 100

            total_investment += investment
            total_market_value += market_value

            writer.writerow([
                ticker,
                buy_price,
                quantity,
                current_price,
                round(investment, 2),
                round(market_value, 2),
                round(profit_loss, 2),
                round(return_percentage, 2)
            ])

        total_profit_loss = total_market_value - total_investment
        total_return = (total_profit_loss / total_investment) * 100

        writer.writerow([
            "TOTAL", "", "", "",
            round(total_investment, 2),
            round(total_market_value, 2),
            round(total_profit_loss, 2),
            round(total_return, 2)
        ])

    print("Portfolio summary saved to portfolio_summary.csv")

def main():
    while True:
        print("\n===== STOCK PORTFOLIO TRACKER =====")
        print("1. Add stock")
        print("2. Update stock price")
        print("3. Display portfolio")
        print("4. Portfolio summary")
        print("5. Export portfolio to CSV")
        print("6. Exit")

        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            add_stock()

        elif choice == "2":
            update_stock()

        elif choice == "3":
            display_portfolio()

        elif choice == "4":
            portfolio_summary()

        elif choice == "5":
            export_csv()

        elif choice == "6":
            print("Thank you for using Stock Portfolio Tracker!")
            break

        else:
            print("Invalid choice! Please enter 1-6.")

if __name__ == "__main__":
    load_portfolio()
    main()




