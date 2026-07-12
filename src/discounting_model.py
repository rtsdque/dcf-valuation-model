"""Bucket 4: discount projected FCFs and both terminal values to present
value, resolve to Enterprise Value -> Equity Value -> implied share price.
"""

import pandas as pd

from revenue_fcf_model import project_revenue_and_fcf, TICKER
from wacc_model import build_wacc
from terminal_value_model import build_terminal_values
from data_sourcing import pull_market_data


def present_value(cash_flow: float, wacc: float, year: int) -> float:
    return cash_flow / ((1 + wacc) ** year)


def enterprise_value(pv_fcfs: list[float], pv_terminal_value: float) -> float:
    return sum(pv_fcfs) + pv_terminal_value


def implied_share_price(ev: float, net_debt: float, diluted_shares: float) -> float:
    equity_value = ev - net_debt
    return equity_value / diluted_shares


def build_dcf_output() -> dict:
    proj = project_revenue_and_fcf()
    wacc_result = build_wacc()
    tv_result = build_terminal_values()
    market = pull_market_data(TICKER)

    wacc = wacc_result["WACC"]
    fcfs = [proj.loc["Unlevered FCF", f"Year {y}"] for y in range(1, 6)]
    pv_fcfs = [present_value(fcf, wacc, year) for year, fcf in enumerate(fcfs, start=1)]

    inc = pd.read_csv(f"data/{TICKER}_income_statement.csv", index_col=0)
    diluted_shares = inc.loc["Diluted Average Shares"].iloc[0]  # FY0, most recent reported
    net_debt = market["total_debt"] - market["total_cash"]

    results = {}
    for method, tv_key in [("Gordon Growth", "Terminal Value - Gordon Growth"),
                            ("Exit Multiple", "Terminal Value - Exit Multiple")]:
        tv = tv_result[tv_key]
        pv_tv = present_value(tv, wacc, 5)  # discounted from Year 5, same as the final projected FCF
        ev = enterprise_value(pv_fcfs, pv_tv)
        price = implied_share_price(ev, net_debt, diluted_shares)
        results[method] = {
            "PV of Terminal Value": pv_tv,
            "Enterprise Value": ev,
            "Equity Value": ev - net_debt,
            "Implied Share Price": price,
        }

    return {
        "WACC": wacc,
        "Sum of PV(FCFs) Years 1-5": sum(pv_fcfs),
        "PV of each FCF year": pv_fcfs,
        "Net Debt": net_debt,
        "Diluted Shares Outstanding": diluted_shares,
        "Current Market Price": market["current_price"],
        "by_method": results,
    }


if __name__ == "__main__":
    out = build_dcf_output()
    print(f"WACC: {out['WACC']:.4%}")
    print(f"Sum of PV(FCFs), Years 1-5: {out['Sum of PV(FCFs) Years 1-5']:,.0f}")
    print(f"Net Debt: {out['Net Debt']:,.0f}")
    print(f"Diluted Shares Outstanding: {out['Diluted Shares Outstanding']:,.0f}")
    print(f"Current Market Price: ${out['Current Market Price']:.2f}")

    for method, r in out["by_method"].items():
        print(f"\n--- {method} ---")
        print(f"  PV of Terminal Value: {r['PV of Terminal Value']:,.0f}")
        print(f"  Enterprise Value: {r['Enterprise Value']:,.0f}")
        print(f"  Equity Value: {r['Equity Value']:,.0f}")
        print(f"  Implied Share Price: ${r['Implied Share Price']:.2f}")
        gap = (r["Implied Share Price"] / out["Current Market Price"] - 1)
        print(f"  Gap vs. Market Price: {gap:+.1%}")
