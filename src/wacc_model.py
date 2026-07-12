"""Bucket 2: WACC construction for TGT."""

import pandas as pd

from data_sourcing import TICKER, pull_market_data

# Sourced 2026-07-12 from Aswath Damodaran's implied ERP dataset (NYU Stern),
# the standard reference the guide points to. Update this if rebuilding the
# model later -- ERP drifts with market conditions and should be re-sourced,
# not treated as a fixed constant.
EQUITY_RISK_PREMIUM = 0.0423


def cost_of_equity(risk_free_rate: float, beta: float, erp: float) -> float:
    return risk_free_rate + beta * erp


def cost_of_debt_pretax(interest_expense: float, total_debt: float) -> float:
    return interest_expense / total_debt


def capital_structure_weights(market_cap: float, total_debt: float) -> tuple[float, float]:
    total_capital = market_cap + total_debt
    return market_cap / total_capital, total_debt / total_capital


def wacc(equity_weight, coe, debt_weight, cod_pretax, tax_rate) -> float:
    return equity_weight * coe + debt_weight * cod_pretax * (1 - tax_rate)


def build_wacc(ticker: str = TICKER) -> dict:
    market = pull_market_data(ticker)
    inc = pd.read_csv(f"data/{ticker}_income_statement.csv", index_col=0)
    inc.columns = [f"FY{-i}" if i else "FY0" for i in range(len(inc.columns))]

    interest_expense = inc.loc["Interest Expense", "FY0"]
    tax_rate = inc.loc["Tax Provision", "FY0"] / inc.loc["Pretax Income", "FY0"]

    coe = cost_of_equity(market["risk_free_rate"], market["beta"], EQUITY_RISK_PREMIUM)
    cod_pretax = cost_of_debt_pretax(interest_expense, market["total_debt"])
    equity_weight, debt_weight = capital_structure_weights(market["market_cap"], market["total_debt"])
    wacc_value = wacc(equity_weight, coe, debt_weight, cod_pretax, tax_rate)

    return {
        "Risk-Free Rate (10yr Treasury)": market["risk_free_rate"],
        "Beta": market["beta"],
        "Equity Risk Premium (Damodaran)": EQUITY_RISK_PREMIUM,
        "Cost of Equity (CAPM)": coe,
        "Interest Expense": interest_expense,
        "Total Debt": market["total_debt"],
        "Cost of Debt (pre-tax)": cod_pretax,
        "Effective Tax Rate": tax_rate,
        "Cost of Debt (after-tax)": cod_pretax * (1 - tax_rate),
        "Market Cap (Equity Value)": market["market_cap"],
        "Equity Weight": equity_weight,
        "Debt Weight": debt_weight,
        "WACC": wacc_value,
    }


PERCENT_FIELDS = {
    "Risk-Free Rate (10yr Treasury)", "Equity Risk Premium (Damodaran)",
    "Cost of Equity (CAPM)", "Cost of Debt (pre-tax)", "Effective Tax Rate",
    "Cost of Debt (after-tax)", "Equity Weight", "Debt Weight", "WACC",
}

if __name__ == "__main__":
    result = build_wacc()
    for k, v in result.items():
        if k in PERCENT_FIELDS:
            print(f"{k}: {v:.4%}")
        elif isinstance(v, float):
            print(f"{k}: {v:,.4f}" if abs(v) < 10 else f"{k}: {v:,.0f}")
        else:
            print(f"{k}: {v}")
