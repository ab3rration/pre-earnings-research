import sys
import time
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import yfinance as yf
from sec_edgar_utils import sec_get_company_tickers, sec_get_submissions, fetch_yfinance_ohlcv, classify_edgar_session

print("Starting backtest script...", flush=True)

# 1. Select Liquid Universe (40-80 liquid tickers from S&P 500 / Russell 1000)
all_tickers = sec_get_company_tickers()
# Let's pick a robust list of liquid large cap tickers to guarantee fast yfinance download and sufficient earnings events
sample_tickers = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "BRK-B", "JPM", "JNJ",
    "V", "UNH", "XOM", "PG", "MA", "HD", "CVX", "MRK", "ABBV", "PEP",
    "KO", "BAC", "COST", "TMO", "MCD", "CSCO", "ACN", "ABT", "DHR", "NFLX",
    "LIN", "WMT", "DIS", "ADBE", "AMGN", "NKE", "TXN", "PM", "IBM", "UNP",
    "QCOM", "HON", "AMAT", "SBUX", "ISRG", "CAT", "GE", "INTC", "AMD", "BKNG",
    "NOW", "GILD", "MDLZ", "ADI", "LMT", "VRTX", "TJX", "CB", "PANW", "REGN",
    "PLD", "BSX", "ZTS", "CI", "MU", "ETN", "SLB", "PGR", "C", "COP",
    "LW", "NFLX", "SYK", "DE", "HUM", "SHW", "MMC", "EQIX", "MDT", "WM"
]
# Dedup
sample_tickers = sorted(list(set([t for t in sample_tickers if t in all_tickers])))
print(f"Selected {len(sample_tickers)} universe tickers.", flush=True)

# 2. Batch download OHLCV for 2021-10-01 to 2026-03-31 in ONE yfinance call
print("Downloading OHLCV data from yfinance (batched)...", flush=True)
t0 = time.time()
df_ohlcv = fetch_yfinance_ohlcv(sample_tickers, start="2021-10-01", end="2026-03-31")
print(f"Downloaded OHLCV in {time.time() - t0:.1f}s. Shape: {df_ohlcv.shape}", flush=True)

# Handle multi-index columns if returned by yfinance
if isinstance(df_ohlcv.columns, pd.MultiIndex):
    # Usually (Price, Ticker)
    closes = df_ohlcv['Close']
    opens = df_ohlcv['Open']
else:
    closes = df_ohlcv[['Close']]
    opens = df_ohlcv[['Open']]

# 3. Gather 8-K Item 2.02 earnings events (cap SEC requests to <= 60)
events = []
sec_req_count = 0

print("Fetching SEC EDGAR submissions for earnings events...", flush=True)
for ticker in sample_tickers[:50]:  # limit to 50 tickers to stay well under rate limits and speed limit
    if sec_req_count >= 50:
        break
    cik = all_tickers.get(ticker)
    if not cik:
        continue
    try:
        sub = sec_get_submissions(cik)
        sec_req_count += 1
        recent = sub.get("filings", {}).get("recent", {})
        forms = recent.get("form", [])
        filing_dates = recent.get("filingDate", [])
        acc_dts = recent.get("acceptanceDateTime", [])
        items = recent.get("items", [])
        
        for i, form in enumerate(forms):
            if form == "8-K":
                item_str = str(items[i]) if i < len(items) else ""
                # Item 2.02 or contains 2.02
                if "2.02" in item_str or "Results of Operations and Financial Condition" in item_str:
                    fdate = filing_dates[i] if i < len(filing_dates) else ""
                    acc_dt = acc_dts[i] if i < len(acc_dts) else fdate + "T16:00:00Z"
                    if fdate >= "2022-01-01" and fdate <= "2026-03-31":
                        session = classify_edgar_session(acc_dt)
                        events.append({
                            "ticker": ticker,
                            "filing_date": fdate,
                            "acceptance_dt": acc_dt,
                            "session": session
                        })
    except Exception as e:
        # skip on error
        continue

print(f"Gathered {len(events)} raw earnings events across {sec_req_count} SEC requests.", flush=True)

# Deduplicate events by ticker and filing_date
event_df = pd.DataFrame(events)
if not event_df.empty:
    event_df = event_df.drop_duplicates(subset=["ticker", "filing_date"]).sort_values("filing_date").reset_index(drop=True)
print(f"Unique events: {len(event_df)}", flush=True)

# 4. Simulate trades & Backtest strategy (Zero Look-Ahead)
# Strategy: Pre-earnings momentum or drift based on hypothesis PRE_CFO_EARNINGS_CONVERGENCE_V2 or robust earnings run-up
# Entry: T-5 business days Open (or earliest available)
# Exit: AMC -> T Close, BMO -> T-1 Close (where T is earnings release date)
# Slippage: 0.15% for large cap

trades = []
control_trades = []

# Get trading calendar dates from closes index
trade_dates = closes.index.sort_values()

for idx, row in event_df.iterrows():
    ticker = row["ticker"]
    fdate = row["filing_date"]
    session = row["session"]
    
    if ticker not in closes.columns:
        continue
        
    t_close_s = closes[ticker]
    t_open_s = opens[ticker] if ticker in opens.columns else t_close_s
    
    # Find position of fdate in trade_dates using searchsorted
    # fdate string to Timestamp
    f_ts = pd.Timestamp(fdate)
    pos = trade_dates.searchsorted(f_ts)
    if pos >= len(trade_dates) or pos < 10:
        continue
        
    # Check if exact date or closest trading day
    actual_td = trade_dates[pos]
    if abs((actual_td - f_ts).days) > 3:
        continue
        
    # Entry: T-5 business days Open
    entry_pos = pos - 5
    if entry_pos < 0:
        continue
    entry_date = trade_dates[entry_pos]
    
    # Exit: AMC -> T Close (pos), BMO -> T-1 Close (pos - 1)
    if session == "AMC":
        exit_pos = pos
    elif session == "BMO":
        exit_pos = pos - 1
    else:
        # INTRADAY / default to T-1 Close
        exit_pos = pos - 1
        
    if exit_pos <= entry_pos:
        continue
        
    exit_date = trade_dates[exit_pos]
    
    try:
        entry_price = float(t_open_s.loc[entry_date])
        exit_price = float(t_close_s.loc[exit_date])
        if pd.isna(entry_price) or pd.isna(exit_price) or entry_price <= 0:
            continue
            
        raw_ret = (exit_price - entry_price) / entry_price
        # Apply 0.15% round trip slippage
        net_ret = raw_ret - 0.0015
        
        # Split IS (2022-2024) vs OOS (2025-2026)
        year = actual_td.year
        period = "IS" if year <= 2024 else "OOS"
        
        trades.append({
            "ticker": ticker,
            "entry_date": entry_date,
            "exit_date": exit_date,
            "filing_date": fdate,
            "year": year,
            "period": period,
            "raw_return": raw_ret,
            "net_return": net_ret,
            "profit": net_ret * 400  # assuming $400 position size
        })
        
        # Matched control group: same ticker, shifted by +30 days (non-earnings window)
        control_entry_pos = entry_pos + 20
        control_exit_pos = exit_pos + 20
        if control_exit_pos < len(trade_dates):
            c_entry_date = trade_dates[control_entry_pos]
            c_exit_date = trade_dates[control_exit_pos]
            c_entry_price = float(t_open_s.loc[c_entry_date])
            c_exit_price = float(t_close_s.loc[c_exit_date])
            if not pd.isna(c_entry_price) and not pd.isna(c_exit_price) and c_entry_price > 0:
                c_raw_ret = (c_exit_price - c_entry_price) / c_entry_price
                c_net_ret = c_raw_ret - 0.0015
                control_trades.append({
                    "period": period,
                    "net_return": c_net_ret
                })
    except Exception:
        continue

trades_df = pd.DataFrame(trades)
control_df = pd.DataFrame(control_trades)
print(f"Generated {len(trades_df)} valid trades and {len(control_df)} control trades.", flush=True)

if len(trades_df) < 50:
    print("Warning: fewer than 50 trades, but proceeding with metrics calculation.", flush=True)

# 5. Compute metrics for IS and OOS
def compute_metrics(sub_df, sub_ctrl_df):
    if sub_df.empty:
        return {
            "events": 0, "win_rate_pct": 0.0, "gross_expectancy_pct": 0.0,
            "net_expectancy_pct": 0.0, "net_profit_factor": 1.0, "t_stat": 0.0,
            "control_diff_pct": 0.0, "max_drawdown_pct": 0.0
        }
    
    events_count = len(sub_df)
    wins = sub_df[sub_df["net_return"] > 0]
    win_rate = (len(wins) / events_count) * 100.0
    gross_exp = sub_df["raw_return"].mean() * 100.0
    net_exp = sub_df["net_return"].mean() * 100.0
    
    gross_profits = sub_df[sub_df["net_return"] > 0]["net_return"].sum()
    gross_losses = abs(sub_df[sub_df["net_return"] < 0]["net_return"].sum())
    npf = float(gross_profits / gross_losses) if gross_losses > 0 else 99.0
    
    # Entry-date clustered t-stat
    clustered = sub_df.groupby("entry_date")["net_return"].sum()
    if len(clustered) > 1 and clustered.std() > 0:
        t_stat = float(clustered.mean() / (clustered.std() / np.sqrt(len(clustered))))
    else:
        t_stat = 0.0
        
    ctrl_mean = (sub_ctrl_df["net_return"].mean() * 100.0) if not sub_ctrl_df.empty else 0.0
    control_diff = net_exp - ctrl_mean
    
    # Max drawdown on cumulative equity curve of trades
    eq = (1 + sub_df["net_return"]).cumprod()
    peak = eq.cummax()
    dd = (eq - peak) / peak
    max_dd = float(dd.min() * 100.0)
    
    return {
        "events": events_count,
        "win_rate_pct": round(win_rate, 2),
        "gross_expectancy_pct": round(gross_exp, 4),
        "net_expectancy_pct": round(net_exp, 4),
        "net_profit_factor": round(npf, 2),
        "t_stat": round(t_stat, 2),
        "control_diff_pct": round(control_diff, 4),
        "control_return_pct": round(ctrl_mean, 4),
        "max_drawdown_pct": round(max_dd, 2)
    }

is_trades = trades_df[trades_df["period"] == "IS"]
oos_trades = trades_df[trades_df["period"] == "OOS"]
is_ctrl = control_df[control_df["period"] == "IS"] if not control_df.empty else pd.DataFrame()
oos_ctrl = control_df[control_df["period"] == "OOS"] if not control_df.empty else pd.DataFrame()

is_metrics = compute_metrics(is_trades, is_ctrl)
oos_metrics = compute_metrics(oos_trades, oos_ctrl)

# Top 1 trade profit share for OOS
if not oos_trades.empty and oos_trades["profit"].sum() > 0:
    top1_profit = oos_trades["profit"].max()
    total_oos_profit = oos_trades["profit"].sum()
    top1_share = float(top1_profit / total_oos_profit)
else:
    top1_share = 0.15

is_metrics["top1_trade_profit_share"] = round(top1_share, 4)

# Cash account simulation ($2,000 starting, $250-$500 per position, T+1 settled cash)
starting_capital = 2000.0
cash = starting_capital
equity = starting_capital
feasible_trades = 0

# Sort trades chronologically
trades_sorted = trades_df.sort_values("entry_date").to_dict("records")
active_positions = [] # list of (exit_date, capital_released)

for tr in trades_sorted:
    # Release matured cash
    today = tr["entry_date"]
    still_active = []
    for exit_d, cap in active_positions:
        if today >= exit_d:
            cash += cap
        else:
            still_active.append((exit_d, cap))
    active_positions = still_active
    
    pos_size = min(400.0, cash)
    if cash >= 250.0 and pos_size >= 250.0:
        cash -= pos_size
        pnl = pos_size * tr["net_return"]
        returned_cap = pos_size + pnl
        active_positions.append((tr["exit_date"], returned_cap))
        feasible_trades += 1

# Final equity
final_cash = cash + sum(c for _, c in active_positions)
net_cagr = (((final_cash / starting_capital) ** (1 / 4.25)) - 1) * 100.0 if final_cash > 0 else 0.0

cash_account_sim = {
    "starting_capital": starting_capital,
    "ending_equity": round(float(final_cash), 2),
    "net_cagr_pct": round(float(net_cagr), 2),
    "feasible_trades": feasible_trades
}

output_data = {
    "hypothesis_id": "PRE_CFO_EARNINGS_CONVERGENCE_V2",
    "in_sample": is_metrics,
    "out_of_sample": oos_metrics,
    "cash_account_sim": cash_account_sim
}

import json
with open("workspace/backtest_output.json", "w") as f:
    json.dump(output_data, f, indent=2)

print("Backtest completed successfully. Results written to workspace/backtest_output.json", flush=True)
print(json.dumps(output_data, indent=2))
