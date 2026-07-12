# Project Synopsis: DCF Valuation Model

## Purpose
Second project in the finance portfolio track (following Ratio Analysis). This is the strongest lever for investment banking specifically — DCF is a genuine technical deliverable IB interviews test directly ("walk me through a DCF"), and it's core, hands-on modeling work rather than IB-adjacent.

## Core Idea
Build a full DCF valuation model for a public company: project unlevered free cash flows, discount them at an appropriately derived WACC, calculate terminal value via two methods, and present the output as a valuation range rather than a single point estimate — emphasizing assumption transparency and sensitivity analysis.

## Explicit Scope: Excel-First, No UI
Consistent with the Ratio Analysis project. Python (or manual research) is used for data sourcing and calculation groundwork; the actual deliverable is a polished Excel workbook — the format an IB analyst or associate would actually build and hand off.

## What Gets Built
- **Revenue build**: Historical revenue trends → forward growth assumptions (driven by reasonable, justified drivers — not arbitrary percentages)
- **Operating model to unlevered FCF**: EBIT → tax-effected EBIT (NOPAT) → + D&A − CapEx − ΔNet Working Capital
- **WACC calculation**:
  - Cost of equity via CAPM (risk-free rate, beta, equity risk premium)
  - Cost of debt (effective interest rate, tax-adjusted)
  - Capital structure weights (market value of equity and debt)
- **Terminal value** — both methods shown:
  - Gordon Growth (perpetuity growth) method
  - Exit multiple method
- **Discounting**: Present value of projected FCFs + present value of terminal value = Enterprise Value → Equity Value → implied share price
- **Sensitivity tables**: WACC vs. terminal growth rate; WACC vs. exit multiple
- **Football field chart**: Integrates DCF-implied valuation range alongside the trading comps range from the Ratio Analysis project — the connective tissue between the two finance projects

## Signal / Why This Project
- Directly tests the modeling skill IB interviews probe hardest
- Demonstrates assumption reasoning, not just formula execution — a DCF is only as credible as its assumptions, and defending them is the actual skill being assessed
- Sensitivity tables and dual terminal value methods signal analyst-grade rigor rather than a "toy DCF"

## Suggested Differentiator
- Don't present a single valuation number — lead with the range and the assumptions driving it
- Briefly justify each key assumption (growth rate, margin trajectory, WACC inputs) in written notes alongside the model, so the reasoning is visible, not just the output
- Tie output directly into the Ratio Analysis project's peer/comps data for a combined DCF + comps football field

## Note on the Finance Plugin
Anthropic's Financial Analysis plugin (via Claude Cowork/Claude Code) can build a full DCF model via a `/dcf` command. Recommended use: build the model by hand first to internalize the reasoning (this is the actual signal for IB interviews), then optionally run the plugin independently and compare outputs as a sanity check or formatting reference — not as a substitute for the hands-on build.

## Requested Next Step
In the dedicated project chat, ask Claude to produce a prerequisites guide in the established format:
- Structured prerequisite buckets (revenue/operating model mechanics, WACC construction, terminal value methods, discounting/output, sensitivity analysis, Excel pipeline)
- Runnable code examples per section
- Per-section checkpoints
- Day-by-day pacing schedule
