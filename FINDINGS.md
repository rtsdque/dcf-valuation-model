# Findings: Target Corporation (TGT) DCF Valuation

**Companion to [ratio-analysis](../ratio-analysis), same company, same peer set (WMT, COST, KR)**

## Assumption Justification

Through the last three fiscal years, TGT's revenue has actually declined
each year (-1.57%, -0.79%, -1.68%), and margins compressed alongside it,
which is the same deterioration the ratio-analysis project's red-flag
detector already caught. Rather than extrapolate that decline forward for
all five projection years, or assume an unexplained snapback to growth, the
model decelerates the decline and lets it turn slightly positive by Year 3,
converging to 2.0% by Year 5. That 2.0% terminal-year rate also anchors the
Gordon Growth terminal value, so the projection and the terminal assumption
tell one consistent story instead of two disconnected ones.

The WACC (7.06%) has one input worth flagging directly rather than burying:
cost of debt was built from TGT's effective rate (interest expense / total
debt = 2.31% pre-tax), which blends in debt issued years ago at lower
rates. It understates what TGT would pay to borrow today, which means the
7.06% WACC is likely a touch conservative (too low), and a higher WACC
would pull every implied price in this model down further, not up. Worth
rebuilding with a current market bond yield if this model gets refined
later.

Terminal value is where the two methods pull apart hardest, and it's a
real finding, not noise. The exit-multiple method implies a 4.95% terminal
growth rate, above the guide's own sustainability ceiling of 2-3%, because
the peer median multiple (21.66x) is dragged up by Walmart and Costco,
both premium, high-multiple names that don't reflect TGT's current
trajectory. Kroger trades at 7.23x, much closer to the 8.81x that Gordon
Growth implies for TGT on its own. Through that lens, Gordon Growth reads
as the more defensible anchor for TGT specifically, and the exit-multiple
result belongs in the range as an upper bound, not as the headline number.

## Valuation Summary

| Method | Implied Share Price | vs. Market ($135.14) |
|---|---|---|
| Gordon Growth (anchor) | $115.63 | -14.4% |
| Exit Multiple (upper bound, peer-group caveat above) | $288.22 | +113.3% |
| Sensitivity range (Gordon Growth, 5x5 grid) | $69 - $252 | - |

The Gordon Growth figure sitting below the current market price doesn't
mean the market is wrong. It means the market may be pricing in a fuller
or faster recovery than this model's deliberately conservative base case
assumes. That's a testable disagreement, not a verdict.

## Reconciling With the Ratio Analysis Project

The comps project found TGT trading at a 46-60% discount to peers across
every multiple, and read that discount as earned given TGT's own
deteriorating ratios. This DCF adds a second, independent angle: even on a
standalone, conservative intrinsic-value basis with no peer comparison at
all, TGT looks close to fairly valued to slightly rich, not cheap. Put
together, the two projects agree TGT isn't a screaming bargain sitting
next to Walmart, Costco, and Kroger. They just get there through different
math, one relative, one intrinsic, which is exactly the kind of
cross-checking a single valuation method can't provide on its own.

## Bottom Line

TGT's discount to peers looks earned rather than overlooked, and a
standalone DCF doesn't independently rescue the bull case either. The
honest range here runs from the high-$60s to the mid-$200s depending on
which assumptions you believe, with $115.63 as the most defensible single
anchor. That's a wide band, and the width is the finding: two hard-to-pin
inputs, WACC and terminal growth, do almost all the work, and pretending
otherwise would be false precision dressed up as rigor.
