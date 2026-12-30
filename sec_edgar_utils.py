#!/usr/bin/env python3
"""
Rate-limit-resilient SEC EDGAR (efts.sec.gov / data.sec.gov) & yfinance helpers.
Uses tenacity exponential backoff on 429/5xx and strict SEC User-Agent compliance.
"""

import time
from datetime import datetime
from typing import Dict, List, Optional
from zoneinfo import ZoneInfo

import pandas as pd
import requests
import yfinance as yf
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

SEC_HEADERS = {
    "User-Agent": "ResearchAgent/1.0 (research@example.com)",
    "Accept-Encoding": "gzip, deflate",
}
ET = ZoneInfo("America/New_York")


class RateLimitError(Exception):
    pass


@retry(
    retry=retry_if_exception_type((RateLimitError, requests.exceptions.RequestException)),
    wait=wait_exponential(multiplier=2, min=2, max=45),
    stop=stop_after_attempt(5),
    reraise=True,
)
def sec_get_json(url: str, params: Optional[dict] = None) -> dict:
    """GET JSON from SEC EDGAR with 429/5xx exponential backoff."""
    time.sleep(0.12)  # Stay well below SEC 10 req/s cap
    resp = requests.get(url, headers=SEC_HEADERS, params=params, timeout=20)
    if resp.status_code in (429, 500, 502, 503, 504):
        raise RateLimitError(f"SEC HTTP {resp.status_code} for {url}")
    resp.raise_for_status()
    return resp.json()


def classify_edgar_session(acceptance_dt_str: str) -> str:
    """
    Convert SEC UTC acceptanceDateTime to America/New_York ET and classify:
      - 'BMO': < 09:30 ET (reaction day = filing trading day T; pre-print exit = T-1 Close)
      - 'INTRADAY': 09:30-16:00 ET (pre-print exit = T-1 Close)
      - 'AMC': >= 16:00 ET (reaction day = T+1; pre-print exit = T Close)
    """
    dt_utc = datetime.fromisoformat(acceptance_dt_str.replace("Z", "+00:00"))
    dt_et = dt_utc.astimezone(ET)
    hm = dt_et.hour * 60 + dt_et.minute
    if hm < 9 * 60 + 30:
        return "BMO"
    if hm >= 16 * 60:
        return "AMC"
    return "INTRADAY"


@retry(
    retry=retry_if_exception_type(Exception),
    wait=wait_exponential(multiplier=2, min=2, max=30),
    stop=stop_after_attempt(4),
    reraise=True,
)
def fetch_yfinance_ohlcv(tickers: List[str], start: str = "2021-10-01", end: str = "2026-12-31") -> pd.DataFrame:
    """Download daily OHLCV from yfinance with retry protection."""
    df = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False, threads=True)
    if df is None or df.empty:
        raise RuntimeError("yfinance returned empty DataFrame")
    return df
