# Rejected Hypotheses Log

Do NOT re-test any hypothesis listed here.

| Date | Hypothesis ID | Summary | Reason Rejected | Key Metrics |
|---|---|---|---|---|
| 2026-12-29 | `PATH_B_DATE_ADVANCEMENT` | Pre-earnings date advancement (`Filing_Lag_Delta <= -3 BD` vs `Q_{t-4}`, `T_sched+1 Open -> Pre-Print Close`) | Failed net return, significance, and 2023-2026 subsample gates | `N=195`, Net35 `+0.45%`, `t=0.81`, 2023-2026 `+0.48%` (`t=0.65`) |
| 2026-12-29 | `AIRLOCK_BUYBACK_VACUUM` | High-buyback (`Top 20% CDD`) stocks on `<= -1%` shock days during `T-15..T-3` blackout (`t+1 Open -> t+2 Close`) | No incremental downside sensitivity; negative net 2-day recovery | `N=2,075`, `AR_Shock=+0.14%`, Net30 `-0.35%`, `t=-0.80` |
| 2026-12-29 | `SYMPATHY_OVERSHOOT` | Large-cap bellwether `<= -7%` crash -> clean `$200M-$3B` same-SIC peer (`<= -3.5%`, zero EDGAR) `D+1 Open -> min(D+5, Pre-Print)` | Failed net return, significance, 2023-2026 subsample, and lost to Contaminated 8-K Control | `N=844`, Net35 `+0.18%`, `t=0.72`, 2023-2026 `-0.65%`, Contam `+0.50%` |
| 2026-12-29 | `FORCED_FLOW_DELETIONS` | Russell 3000 outright deletions / boundary migrations post-rebalance reversal | Negative dose-response & null T+10/T+5 returns | R3000 `N=87` `T+5 -3.25%`; Meridian `N=1,121` `-0.609%` (`t=-1.01`) |
| 2026-12-30 | `PRE_VOL_COMPRESSION_RATIO_V1` | Pre-Earnings Implied-Realized Volatility Compression Divergence | While point-in-time implementation logic and SEC EDGAR session timing are correctly executed without look-ahead bias, the out-of-sample performance fails multiple mandatory hard kill gates: Net Profit Factor is 1.06 (below 1.25), t-stat is 0.81 (below 2.0), and the control group outperformance is only +0.0195% per trade (below the +0.25% minimum requirement). | OOS N=1456, PF=1.06, Exp=0.11%, t=0.81, CtrlDiff=0.02% |
| 2026-12-30 | `EARNINGS_CONGESTION_SPILLOVER_V1` | Same-Day Sector Earnings Congestion Liquidity Spillover | The out-of-sample test fails multiple hard kill gates, recording only 43 events (below the 60 minimum requirement), a net profit factor of 1.15 (below 1.25), and a t-stat of 0.36 (below 2.0). | OOS N=43, PF=1.15, Exp=0.09%, t=0.36, CtrlDiff=0.05% |
