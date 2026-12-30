# Autonomous Pre-Earnings Multi-Agent Research Pipeline (`nanobot-ai`)

Zero-cost autonomous research pipeline using `HKUDS/nanobot` (`nanobot-ai`), SEC EDGAR `8-K` Item 2.02 timestamps, and `yfinance` running twice daily on GitHub Actions (`0 8,20 * * *` UTC).

## Architecture
- **`scout` -> `quant` -> `auditor`** sequential gated pipeline in `run_research_cycle.py`
- **Free-Tier Resilience:** Native `nanobot` `fallback_models` (`gemini-3.5-flash-lite` -> `gemini-3.5-flash` -> `openrouter` free tier -> local `ollama`) + `tenacity` exponential backoff on `429`/5xx errors.
- **Ingested Knowledge:** `workspace/PRE_EARNINGS_KNOWLEDGE_BASE.md` & `reports/rejected_log.md` prevent agents from repeating previously falsified strategies (`PATH_B_DATE_ADVANCEMENT`, `AIRLOCK_BUYBACK_VACUUM`, `SYMPATHY_OVERSHOOT`, `FORCED_FLOW_DELETIONS`).
- **Hard OOS Kill Gates (2025–2026):** `N >= 60`, Net PF `>= 1.25`, Net Expectancy `> 0`, `t-stat >= 2.0`, beats matched non-earnings control by `>= +0.25%`, zero look-ahead bias.

## Setup & Deploy to Private GitHub Repo

```bash
# 1. Authenticate GitHub CLI (if not already logged in)
gh auth login

# 2. Create a private GitHub repository and push
gh repo create pre-earnings-research --private --source=. --remote=origin --push

# 3. Set GEMINI_API_KEY (and optional OPENROUTER_API_KEY fallback) in GitHub Secrets
gh secret set GEMINI_API_KEY --body "YOUR_GEMINI_API_KEY"
# Optional free-tier fallback:
# gh secret set OPENROUTER_API_KEY --body "YOUR_OPENROUTER_API_KEY"

# 4. Trigger the first live cloud run immediately
gh workflow run autonomous_research.yml

# 5. Watch run progress
gh run watch
```

## Local Testing
```bash
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
.venv_nanobot/bin/python run_research_cycle.py --dry-run
.venv_nanobot/bin/python run_research_cycle.py
```
