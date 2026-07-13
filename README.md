# DCF Valuation Model

Full discounted cash flow valuation for Target Corporation (TGT), continuing
the finance portfolio track started in
[ratio-analysis](../ratio-analysis). Deliverable is a polished, live-formula
Excel workbook rather than a Python-computed report. The DCF is only
credible if changing an assumption (WACC, growth rate) flows through every
downstream tab automatically, the way a real analyst's model works.

## Target Company

- **TGT** (Target Corporation), same company as the ratio analysis project,
  so the DCF valuation range can plug directly into a combined football
  field alongside the trading comps range already built there.

## Project Structure

- `docs/`: project synopsis and prerequisites guide
- `data/`: raw pulled financials/market data (CSV, gitignored)
- `src/`: data sourcing + workbook-building scripts
- `output/`: generated workbook (committed, viewable/downloadable on GitHub)

## Setup

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**Note on rerunning the pipeline**: `src/build_workbook.py` pulls the
trading comps football-field range from the
[ratio-analysis](https://github.com/rtsdque/ratio-analysis-tool) project
via a relative path (`../ratio-analysis/output/ratio_analysis.xlsx`), so
fully rebuilding the workbook from scratch requires cloning that repo as a
sibling directory to this one. The committed `output/dcf_valuation.xlsx`
in this repo works standalone regardless, since it's the finished output,
not a live link.

## Build Phases

See `docs/dcf-project-synopsis.md` and `docs/dcf-prerequisites-guide.md` for
full detail.

1. Revenue build + unlevered FCF
2. WACC construction
3. Terminal value (Gordon Growth + Exit Multiple)
4. Discounting to implied share price
5. Sensitivity tables (WACC vs. growth, WACC vs. exit multiple)
6. Excel pipeline with live formulas + football field (combined with
   ratio-analysis comps)
7. Review, assumption justification notes, polish
