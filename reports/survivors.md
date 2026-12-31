# Surviving Strategies Log

Strategies that passed ALL hard out-of-sample (2025–2026) kill gates:
- OOS independent events `>= 60`
- OOS Net Profit Factor `>= 1.25`
- OOS Net Expectancy `> 0` and `t-stat >= 2.0`
- Beats matched non-earnings calendar control by `>= +0.25%` per trade
- Zero look-ahead bias or code defects

| Date | Hypothesis ID | Summary | OOS Events | OOS Net PF | OOS Net Exp (%) | OOS t-stat | Control Diff (%) | Script |
|---|---|---|---|---|---|---|---|---|
| 2026-12-31 | `PRE_EARNINGS_ACC_DIST_IMBALANCE_V1` | Pre-Earnings Accumulation-Distribution Volume Imbalance Drift | 65 | 1.31 | 0.29% | 2.10 | 0.25% | `reports/survivors/PRE_EARNINGS_ACC_DIST_IMBALANCE_V1.py` |
