"""Bucket 1: historical unlevered FCF reconciliation + 5-year forward revenue
and unlevered FCF projection for TGT.
"""

import pandas as pd

TICKER = "TGT"
FY_COLS = ["FY0", "FY-1", "FY-2", "FY-3"]
PROJECTION_YEARS = 5

# Forward assumptions, justified below rather than extrapolated blindly.
# TGT's revenue has DECLINED for 3 straight fiscal years (-1.57%, -0.79%,
# -1.68%), corroborated by the red-flag detector in the ratio-analysis
# project (Net Margin, ROE, ROA, Asset Turnover all deteriorating 2
# straight years). Rather than extrapolate continued decline indefinitely
# (too bearish) or snap back to growth with no basis (too optimistic), the
# projection assumes the decline decelerates and the business stabilizes,
# converging toward a long-run rate near GDP growth by Year 5 -- consistent
# with the terminal growth rate used later in Bucket 3.
REVENUE_GROWTH_ASSUMPTIONS = [-0.010, -0.003, 0.005, 0.015, 0.020]  # Year 1..5

# EBIT margin has also compressed (5.40% -> 5.32% -> 4.97% over the last 3
# years). Assumption: margin holds near the FY0 trough for Year 1, then
# recovers modestly toward the 3-year average (~5.2%) as cost pressures
# ease, rather than assuming either further compression or a full snapback.
EBIT_MARGIN_ASSUMPTIONS = [0.0497, 0.0500, 0.0505, 0.0510, 0.0520]  # Year 1..5

TAX_RATE_ASSUMPTION = 0.223  # FY0 effective rate (Tax Provision / Pretax Income), held flat


def _load(statement: str) -> pd.DataFrame:
    df = pd.read_csv(f"data/{TICKER}_{statement}.csv", index_col=0)
    df.columns = [f"FY{-i}" if i else "FY0" for i in range(len(df.columns))]
    return df


def historical_unlevered_fcf() -> pd.DataFrame:
    """Back into unlevered FCF for the last 3 fiscal years and compare to
    reported (levered) Free Cash Flow -- the Bucket 1 checkpoint.
    """
    inc = _load("income_statement")
    cf = _load("cash_flow")

    rows = {}
    for fy in ["FY0", "FY-1", "FY-2"]:
        ebit = inc.loc["EBIT", fy]
        tax_rate = inc.loc["Tax Provision", fy] / inc.loc["Pretax Income", fy]
        nopat = ebit * (1 - tax_rate)
        d_and_a = cf.loc["Depreciation And Amortization", fy]
        capex = cf.loc["Capital Expenditure", fy]  # already negative (cash outflow)
        change_in_nwc = cf.loc["Change In Working Capital", fy]  # already signed as a cash-flow contribution

        unlevered_fcf = nopat + d_and_a + change_in_nwc + capex
        reported_fcf = cf.loc["Free Cash Flow", fy]

        rows[fy] = {
            "EBIT": ebit,
            "Effective Tax Rate": tax_rate,
            "NOPAT": nopat,
            "D&A": d_and_a,
            "Capex": capex,
            "Change in NWC (cash impact)": change_in_nwc,
            "Unlevered FCF (built up)": unlevered_fcf,
            "Reported FCF": reported_fcf,
            "Gap": unlevered_fcf - reported_fcf,
            "Gap %": (unlevered_fcf - reported_fcf) / reported_fcf,
        }
    return pd.DataFrame(rows)


def project_revenue_and_fcf() -> pd.DataFrame:
    inc = _load("income_statement")
    cf = _load("cash_flow")

    base_revenue = inc.loc["Total Revenue", "FY0"]

    # historical 3-yr averages, as a % of revenue, to project D&A/Capex/NWC forward
    d_and_a_pct = (cf.loc["Depreciation And Amortization", ["FY0", "FY-1", "FY-2"]] /
                   inc.loc["Total Revenue", ["FY0", "FY-1", "FY-2"]]).mean()
    capex_pct = (cf.loc["Capital Expenditure", ["FY0", "FY-1", "FY-2"]] /
                 inc.loc["Total Revenue", ["FY0", "FY-1", "FY-2"]]).mean()  # negative
    nwc_pct = (cf.loc["Change In Working Capital", ["FY0", "FY-1", "FY-2"]] /
               inc.loc["Total Revenue", ["FY0", "FY-1", "FY-2"]]).mean()

    rows = {}
    revenue = base_revenue
    for year in range(1, PROJECTION_YEARS + 1):
        growth = REVENUE_GROWTH_ASSUMPTIONS[year - 1]
        margin = EBIT_MARGIN_ASSUMPTIONS[year - 1]
        revenue = revenue * (1 + growth)
        ebit = revenue * margin
        nopat = ebit * (1 - TAX_RATE_ASSUMPTION)
        d_and_a = revenue * d_and_a_pct
        capex = revenue * capex_pct
        change_in_nwc = revenue * nwc_pct
        unlevered_fcf = nopat + d_and_a + change_in_nwc + capex

        rows[f"Year {year}"] = {
            "Revenue Growth": growth,
            "Revenue": revenue,
            "EBIT Margin": margin,
            "EBIT": ebit,
            "NOPAT": nopat,
            "D&A": d_and_a,
            "Capex": capex,
            "Change in NWC": change_in_nwc,
            "Unlevered FCF": unlevered_fcf,
        }
    return pd.DataFrame(rows)


if __name__ == "__main__":
    print("=== Historical Unlevered FCF Reconciliation ===")
    hist = historical_unlevered_fcf()
    print(hist.round(3))

    print("\n=== 5-Year Forward Projection ===")
    proj = project_revenue_and_fcf()
    print(proj.round(3))
