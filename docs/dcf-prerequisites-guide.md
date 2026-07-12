# Prerequisites Guide: DCF Valuation Model

Companion to `dcf-project-synopsis.md`. Structured in prerequisite buckets with runnable examples, checkpoints, and a day-by-day pacing schedule.

---

## Bucket 1: Revenue & Operating Model Mechanics

**Why**: The DCF's credibility rests on the free cash flow build — get this wrong and everything downstream (however precise) is meaningless.

- Revenue projection approaches: top-down (market size × share) vs. bottom-up (unit economics) vs. simple growth-rate extrapolation off historicals
- Building from EBIT down to unlevered free cash flow:
  - EBIT → less taxes (at the marginal/effective rate) = NOPAT (tax-effected EBIT)
  - + D&A (non-cash addback)
  - − CapEx (reinvestment in the business)
  - − Increase in Net Working Capital (cash tied up in operations)
  - = Unlevered Free Cash Flow
- Why "unlevered" — FCF before financing effects, since the discount rate (WACC) already accounts for capital structure

**Runnable example**:
```python
def unlevered_fcf(ebit, tax_rate, d_and_a, capex, change_in_nwc):
    nopat = ebit * (1 - tax_rate)
    return nopat + d_and_a - capex - change_in_nwc
```

**Checkpoint**: Using your company's last 3 years of actuals, back into unlevered FCF for each year by hand, and confirm it roughly reconciles with reported free cash flow (small differences are fine — the point is understanding the bridge).

---

## Bucket 2: WACC Construction

**Why**: The discount rate has an outsized effect on valuation — small changes swing the output significantly, so understanding *why* each input is what it is matters more than the formula itself.

- **Cost of Equity (CAPM)**: Risk-free rate (10-year Treasury yield) + Beta × Equity Risk Premium
  - Where to source beta (Bloomberg, Yahoo Finance, or calculate via regression against a market index)
  - Where to source ERP (Damodaran's published data is the standard reference)
- **Cost of Debt**: Effective interest rate on existing debt (interest expense / total debt), tax-adjusted since interest is tax-deductible
- **Capital structure weights**: Market value of equity (market cap) and market/book value of debt, converted to weights

**Runnable example**:
```python
def cost_of_equity(risk_free_rate, beta, equity_risk_premium):
    return risk_free_rate + beta * equity_risk_premium

def wacc(equity_weight, cost_of_equity, debt_weight, cost_of_debt, tax_rate):
    return (equity_weight * cost_of_equity) + (debt_weight * cost_of_debt * (1 - tax_rate))
```

**Checkpoint**: Calculate a full WACC for your company from scratch, sourcing each input (risk-free rate, beta, ERP, cost of debt, weights) and writing one sentence justifying each choice.

---

## Bucket 3: Terminal Value Methods

**Why**: Terminal value often makes up 60-80% of total DCF value — understanding both standard methods (and why they can disagree) is essential to defending the model.

- **Gordon Growth (Perpetuity Growth) Method**: Terminal Value = Final Year FCF × (1 + g) / (WACC − g)
  - Why g must be conservative (typically ≤ long-run GDP growth, ~2-3%)
- **Exit Multiple Method**: Terminal Value = Final Year EBITDA × Exit Multiple (sourced from comparable company trading multiples — ties directly to your Ratio Analysis comps module)
- Why building both matters: if they imply wildly different terminal growth rates or multiples, that's a signal to revisit assumptions

**Runnable example**:
```python
def terminal_value_gordon_growth(final_fcf, wacc, growth_rate):
    return final_fcf * (1 + growth_rate) / (wacc - growth_rate)

def terminal_value_exit_multiple(final_ebitda, exit_multiple):
    return final_ebitda * exit_multiple
```

**Checkpoint**: Compute terminal value both ways for your company. If they diverge significantly, back out the implied growth rate from the exit multiple method (or implied multiple from the growth method) and sanity-check which assumption set looks more reasonable.

---

## Bucket 4: Discounting & Output

**Why**: This is where the model resolves into a usable valuation — Enterprise Value down to an implied share price.

- Discount each projected year's FCF back to present value using WACC
- Discount terminal value back to present value (same WACC, discounted from the final projection year)
- Sum of PV(FCFs) + PV(Terminal Value) = Enterprise Value
- Enterprise Value − Net Debt + Cash = Equity Value
- Equity Value / Diluted Shares Outstanding = Implied Share Price

**Runnable example**:
```python
def present_value(cash_flow, wacc, year):
    return cash_flow / ((1 + wacc) ** year)

def enterprise_value(pv_fcfs, pv_terminal_value):
    return sum(pv_fcfs) + pv_terminal_value

def implied_share_price(enterprise_value, net_debt, shares_outstanding):
    equity_value = enterprise_value - net_debt
    return equity_value / shares_outstanding
```

**Checkpoint**: Produce a full implied share price for your company and compare it to the current trading price — write a short note on what would explain any gap (market pricing in different growth/margin assumptions, a control premium, etc.).

---

## Bucket 5: Sensitivity Analysis

**Why**: A single-point valuation is a weak signal; showing how the answer changes with assumptions is what reads as analyst-grade.

- Two-variable data tables: WACC vs. terminal growth rate; WACC vs. exit multiple
- How to build these natively in Excel (Data Table feature under What-If Analysis) so they're live and interactive, not hardcoded
- Interpreting the resulting valuation range rather than defending a single number

**Checkpoint**: Build both sensitivity tables in Excel with at least 5x5 grids, and identify the range of implied share prices across reasonable assumption bounds.

---

## Bucket 6: Excel Pipeline & Football Field Integration

**Why**: Same principle as Ratio Analysis — the deliverable is a polished, analyst-grade workbook, and this project should visually connect to that one.

- Structuring the workbook: assumptions tab → operating model tab → WACC tab → DCF/terminal value tab → sensitivity tab → summary/football field tab
- Writing the model natively in Excel (recommended for a DCF, since live formula linkages and sensitivity tables are core to how real analysts build these) vs. writing values in from Python
- Football field chart combining: DCF valuation range, exit-multiple-implied range, and the trading comps range from the Ratio Analysis project — one visual showing where all methods converge or diverge

**Checkpoint**: Open the finished workbook and confirm that changing a single assumption (e.g., WACC) flows through and updates every downstream tab and chart automatically.

---

## Day-by-Day Pacing Schedule

| Day | Focus | Output |
|---|---|---|
| 1 | Bucket 1 | Revenue build + unlevered FCF projections for 5 forward years |
| 2 | Bucket 2 | Full WACC calculated and justified |
| 3 | Bucket 3 | Terminal value computed both ways, discrepancy reconciled |
| 4 | Bucket 4 | Full DCF resolved to implied share price, compared to market price |
| 5 | Bucket 5 | Sensitivity tables built in Excel |
| 6 | Bucket 6 (setup) | Workbook structured, tabs linked, football field drafted |
| 7 | Review & polish | Assumption justification notes written, plugin comparison run, final polish pass |

---

## Resources (ranked)
1. Aswath Damodaran's valuation materials (NYU Stern) — ERP data, valuation methodology, terminal value theory
2. Company 10-K / investor relations materials — for revenue drivers and historical actuals
3. 10-year Treasury yield (any financial data source) — risk-free rate input
4. Excel's What-If Analysis / Data Table documentation — for building live sensitivity tables

---

## Notes for Claude Code
Provide `dcf-project-synopsis.md`, this guide, and the Ratio Analysis output files for full context — the football field chart in Bucket 6 depends on the peer/comps data already built in the Ratio Analysis project.
