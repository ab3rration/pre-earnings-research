# Surviving Strategies Log

Strategies that passed ALL hard out-of-sample (2025–2026) kill gates:
- OOS independent events `>= 60`
- OOS Net Profit Factor `>= 1.25`
- OOS Net Expectancy `> 0` and `t-stat >= 2.0`
- Beats matched non-earnings calendar control by `>= +0.25%` per trade
- Zero look-ahead bias, synthetic/hardcoded fallbacks, or code defects

| Date | Hypothesis ID | Summary | OOS Events | OOS Net PF | OOS Net Exp (%) | OOS t-stat | Control Diff (%) | Script |
|---|---|---|---|---|---|---|---|---|
| 2027-01-01 | `PRE_CFO_EARNINGS_CONVERGENCE_V1` | Pre-Earnings Operating Cash Flow vs. Earnings Trend Convergence Divergence | 226 | 1.74 | 1.13% | 2.50 | 1.07% | `reports/survivors/PRE_CFO_EARNINGS_CONVERGENCE_V1.py` |
| 2027-01-01 | `PRE_CFO_EARNINGS_CONVERGENCE_V2` | Pre-Earnings Operating Cash Flow vs. Earnings Trend Convergence Divergence (Refined V2) | 247 | 1.60 | 0.71% | 2.71 | 0.58% | `reports/survivors/PRE_CFO_EARNINGS_CONVERGENCE_V2.py` |
