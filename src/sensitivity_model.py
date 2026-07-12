"""Bucket 5: sensitivity ranges for WACC x terminal growth and WACC x exit
multiple, validated in Python before being rebuilt as live formulas in the
Excel workbook (Bucket 6) -- Excel's own What-If Data Table feature isn't
something xlsxwriter can generate, so the live grid in the workbook uses
per-cell formulas instead; this module exists to pick and sanity-check the
bounds those formulas will use.
"""

from revenue_fcf_model import project_revenue_and_fcf, TICKER
from wacc_model import build_wacc
from discounting_model import present_value, enterprise_value, implied_share_price
from data_sourcing import pull_market_data
import pandas as pd

WACC_RANGE = [0.0556, 0.0631, 0.0706, 0.0781, 0.0856]  # base WACC (7.06%) +/- 0.75% steps
GROWTH_RANGE = [0.010, 0.015, 0.020, 0.025, 0.030]      # capped at 3% per the guide's GDP-growth ceiling
EXIT_MULTIPLE_RANGE = [8.0, 12.0, 16.0, 20.0, 24.0]     # spans KR's 7.23x / Gordon-implied 8.81x up past peer median 21.66x


def _shared_inputs():
    proj = project_revenue_and_fcf()
    market = pull_market_data(TICKER)
    inc = pd.read_csv(f"data/{TICKER}_income_statement.csv", index_col=0)
    diluted_shares = inc.loc["Diluted Average Shares"].iloc[0]
    net_debt = market["total_debt"] - market["total_cash"]
    fcfs = [proj.loc["Unlevered FCF", f"Year {y}"] for y in range(1, 6)]
    final_ebitda = proj.loc["EBIT", "Year 5"] + proj.loc["D&A", "Year 5"]
    return fcfs, final_ebitda, net_debt, diluted_shares


def gordon_growth_sensitivity() -> pd.DataFrame:
    fcfs, _, net_debt, diluted_shares = _shared_inputs()
    grid = pd.DataFrame(index=[f"{w:.2%}" for w in WACC_RANGE], columns=[f"{g:.1%}" for g in GROWTH_RANGE])
    for w in WACC_RANGE:
        pv_fcfs = [present_value(fcf, w, year) for year, fcf in enumerate(fcfs, start=1)]
        for g in GROWTH_RANGE:
            final_fcf = fcfs[-1]
            tv = final_fcf * (1 + g) / (w - g)
            pv_tv = present_value(tv, w, 5)
            ev = enterprise_value(pv_fcfs, pv_tv)
            price = implied_share_price(ev, net_debt, diluted_shares)
            grid.loc[f"{w:.2%}", f"{g:.1%}"] = round(price, 2)
    return grid


def exit_multiple_sensitivity() -> pd.DataFrame:
    fcfs, final_ebitda, net_debt, diluted_shares = _shared_inputs()
    grid = pd.DataFrame(index=[f"{w:.2%}" for w in WACC_RANGE], columns=[f"{m:.1f}x" for m in EXIT_MULTIPLE_RANGE])
    for w in WACC_RANGE:
        pv_fcfs = [present_value(fcf, w, year) for year, fcf in enumerate(fcfs, start=1)]
        for m in EXIT_MULTIPLE_RANGE:
            tv = final_ebitda * m
            pv_tv = present_value(tv, w, 5)
            ev = enterprise_value(pv_fcfs, pv_tv)
            price = implied_share_price(ev, net_debt, diluted_shares)
            grid.loc[f"{w:.2%}", f"{m:.1f}x"] = round(price, 2)
    return grid


if __name__ == "__main__":
    print("=== Gordon Growth: WACC (rows) x Terminal Growth Rate (cols) ===")
    print(gordon_growth_sensitivity())

    print("\n=== Exit Multiple: WACC (rows) x Exit Multiple (cols) ===")
    print(exit_multiple_sensitivity())
