"""Bucket 3: terminal value via Gordon Growth and Exit Multiple, reconciled."""

import yfinance as yf

from revenue_fcf_model import project_revenue_and_fcf
from wacc_model import build_wacc

PEERS = ["WMT", "COST", "KR"]  # same peer set as the ratio-analysis project
TERMINAL_GROWTH_RATE = 0.020  # matches Year 5 revenue growth assumption for internal consistency


def peer_ev_ebitda_median(peers: list[str] = PEERS) -> float:
    """Sourced live from the same peer set used in the ratio-analysis comps
    module, so the exit multiple ties directly back to that project.
    """
    multiples = []
    for ticker in peers:
        t = yf.Ticker(ticker)
        info, fi = t.info, t.fast_info
        ev = fi.last_price * fi.shares + info["totalDebt"] - info["totalCash"]
        ebitda = info["ebitda"]
        multiples.append(ev / ebitda)
    multiples.sort()
    n = len(multiples)
    return multiples[n // 2] if n % 2 else (multiples[n // 2 - 1] + multiples[n // 2]) / 2


def terminal_value_gordon_growth(final_fcf: float, wacc: float, growth_rate: float) -> float:
    return final_fcf * (1 + growth_rate) / (wacc - growth_rate)


def terminal_value_exit_multiple(final_ebitda: float, exit_multiple: float) -> float:
    return final_ebitda * exit_multiple


def build_terminal_values() -> dict:
    proj = project_revenue_and_fcf()
    wacc_result = build_wacc()
    wacc = wacc_result["WACC"]

    final_fcf = proj.loc["Unlevered FCF", "Year 5"]
    final_ebit = proj.loc["EBIT", "Year 5"]
    final_d_and_a = proj.loc["D&A", "Year 5"]
    final_ebitda = final_ebit + final_d_and_a

    exit_multiple = peer_ev_ebitda_median()

    tv_gg = terminal_value_gordon_growth(final_fcf, wacc, TERMINAL_GROWTH_RATE)
    tv_exit = terminal_value_exit_multiple(final_ebitda, exit_multiple)

    # Implied growth rate the exit-multiple TV would represent under Gordon Growth,
    # solved algebraically from TV = FCF*(1+g)/(WACC-g)  =>  g = (TV*WACC - FCF) / (TV + FCF)
    implied_growth = (tv_exit * wacc - final_fcf) / (tv_exit + final_fcf)

    # Implied exit multiple the Gordon Growth TV would represent
    implied_multiple = tv_gg / final_ebitda

    return {
        "Final Year (Year 5) Unlevered FCF": final_fcf,
        "Final Year (Year 5) EBITDA": final_ebitda,
        "WACC": wacc,
        "Terminal Growth Rate (g)": TERMINAL_GROWTH_RATE,
        "Peer Median EV/EBITDA (exit multiple)": exit_multiple,
        "Terminal Value - Gordon Growth": tv_gg,
        "Terminal Value - Exit Multiple": tv_exit,
        "TV Gap %": (tv_gg - tv_exit) / tv_exit,
        "Implied growth rate from Exit Multiple method": implied_growth,
        "Implied exit multiple from Gordon Growth method": implied_multiple,
    }


PERCENT_FIELDS = {"WACC", "Terminal Growth Rate (g)", "TV Gap %", "Implied growth rate from Exit Multiple method"}
MULTIPLE_FIELDS = {"Peer Median EV/EBITDA (exit multiple)", "Implied exit multiple from Gordon Growth method"}

if __name__ == "__main__":
    result = build_terminal_values()
    for k, v in result.items():
        if k in PERCENT_FIELDS:
            print(f"{k}: {v:.4%}")
        elif k in MULTIPLE_FIELDS:
            print(f"{k}: {v:.2f}x")
        else:
            print(f"{k}: {v:,.0f}")
