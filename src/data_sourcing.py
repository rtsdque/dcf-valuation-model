"""Pull historical financials and market data needed for the TGT DCF."""

import yfinance as yf
import pandas as pd

TICKER = "TGT"


def pull_statements(ticker: str) -> dict[str, pd.DataFrame]:
    t = yf.Ticker(ticker)
    return {
        "income_statement": t.financials,
        "balance_sheet": t.balance_sheet,
        "cash_flow": t.cashflow,
    }


def pull_market_data(ticker: str) -> dict:
    t = yf.Ticker(ticker)
    info = t.info
    fi = t.fast_info
    risk_free_rate = yf.Ticker("^TNX").fast_info.last_price / 100  # ^TNX quoted in percent
    return {
        "beta": info["beta"],
        "shares_outstanding": fi.shares,
        "current_price": fi.last_price,
        "market_cap": fi.last_price * fi.shares,
        "total_debt": info["totalDebt"],
        "total_cash": info["totalCash"],
        "risk_free_rate": risk_free_rate,
    }


if __name__ == "__main__":
    statements = pull_statements(TICKER)
    for name, df in statements.items():
        path = f"data/{TICKER}_{name}.csv"
        df.to_csv(path)
        print(f"saved {path}  shape={df.shape}")

    market = pull_market_data(TICKER)
    print("\n--- Market data ---")
    for k, v in market.items():
        print(f"{k}: {v}")
