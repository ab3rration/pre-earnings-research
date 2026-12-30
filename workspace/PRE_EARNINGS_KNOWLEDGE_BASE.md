# PRE-EARNINGS RESEARCH KNOWLEDGE BASE (INGESTED FROM WORKSPACE)

All autonomous agents (`scout`, `quant`, `auditor`) MUST internalize these verified empirical findings and anti-leakage rules before proposing, coding, or auditing any hypothesis.

---

## 1. ALREADY TESTED & KILLED HYPOTHESES (DO NOT REPEAT)

1. **Pre-Earnings Date Advancement (`PATH_B_DECISION.md` — KILLED):**
   - Hypothesis: Companies advancing `Q_t` `8-K` Item 2.02 release by `>= 3` business days vs `Q_{t-4}` drift positively before the release.
   - Verified Result (`N=195` honest `T_sched + 1 Open -> Pre-Print Close`): `+0.45%` net 35 bps (`t=0.81`), `2023-2026` `+0.48%` (`t=0.65`, median `-1.32%`). Fixed `E-5/E-3/E-2` proxies were also negative net (`-0.76%` to `-0.26%`).

2. **Buyback Blackout Vacuum (`AIRLOCK_DECISION.md` — KILLED):**
   - Hypothesis: High-buyback (`Top 20% CDD >= 2.72%` annual DV) `$250M-$3B` stocks drop more on `<= -1.0%` benchmark shock days during `T-15..T-3` blackout and bounce over `t+1 Open -> t+2 Close`.
   - Verified Result (`N=2,075`): `AR_shock = +0.14%` (no incremental downside sensitivity vs Normal `+0.14%` or Zero-CDD `-0.42%`); net 30 bps recovery `-0.35%` (`t=-0.80`).

3. **Peer Sympathy Overshoot (`SYMPATHY_DECISION.md` — KILLED):**
   - Hypothesis: Large-cap bellwether `<= -7%` earnings crash causes clean `$200M-$3B` same-SIC peers (`<= -3.5%`, zero EDGAR filings on `D_0-1..D_0`) to mean-revert over `D_0+1 Open -> min(D_0+5, Pre-Print) Close`.
   - Verified Result (`N=844`): `+0.18%` net 35 bps (`t=0.72`), `2023-2026` `-0.65%` (`t=-0.37`), and the Contaminated 8-K Control actually outperformed (`+0.50%` vs `+0.18%`).

4. **Index Deletion Reversal (`FORCED FLOW` & `MERIDIAN` — KILLED):**
   - R3000 outright deletions (`N=87`): `T+5 -3.25%` (`p=0.0262`), `Q5 -8.37%` T+10. Russell boundary migrations (`N=1,121`): `-0.609%` (`t=-1.009`).

5. **Unconditional Day-0 PEAD / Form NT Regex (`PEAD Phase 1/2B/5`, `Project Nova` — KILLED):**
   - Unconditional Day-0 continuation failed; Form NT regex severity failed 90% precision gate (`+0.729pp`, `p=0.6174`).

---

## 2. CRITICAL ANTI-LEAKAGE & MICROSTRUCTURE RULES

1. **Exact `8-K` Item 2.02 Session Timing (`acceptanceDateTime` -> `America/New_York` ET):**
   - `>= 16:00 ET` (`AMC`): Reaction day is `T+1`; Pre-Print Exit is `T Close` (3:55-4:00 PM ET before the release).
   - `< 09:30 ET` (`BMO`): Reaction day is `T`; Pre-Print Exit is `T-1 Close`.
   - **NEVER** assume 100% of `8-K` filings are `AMC`.
2. **Zero Same-Bar Look-Ahead:**
   - Never condition on `Close_t` or `Gap_t` and claim `Open_t` or `Close_t` execution. Entry must be strictly `>= Open_{t+1}` after all conditioning signals are public.
3. **Intraday Repricing Speed (`PEAD-Intraday 1.1`):**
   - 41.4% of the Day-0 move is already priced by `09:30 ET`, 64.7% by `10:00 ET`, and 83.9% by `12:00 ET`.
4. **XBRL Point-in-Time Rule (`PEAD Phase 5` forensic fix):**
   - Always filter XBRL facts by `filed < T_decision` (never `end <= T_decision`), deduplicate `(end, filed)`, and difference YTD cumulative cash flows properly.
5. **No Synthetic/MD5 Fallbacks:**
   - Zero `hashlib.md5` or placeholder data. If data is missing, drop the event honestly.
6. **Hard Account & Friction Constraints:**
   - `< $2,000` Fidelity retail **cash account**: long-only, `$0` commissions, no margin/shorting, `T+1` settled cash, `$250–$500` per position.
   - Slippage/spread: `0.15%` RT for mega/large-cap (`ADV > $20M`), `0.40%` RT for mid/small-cap.
7. **Parsimony Principle (`Project Echo` / `Project Orion`):**
   - Complex noisy XBRL/ML models consistently lose to simple, economically anchored baselines. Keep signals clean and testable.
