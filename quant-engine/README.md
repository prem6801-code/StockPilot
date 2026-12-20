# StockPilot Quant Engine

Daily NIFTY 500 screening API with a provider abstraction, MongoDB persistence, reusable technical indicators, fundamental normalization, separate short-/long-term scoring and daily recommendation snapshots.

## Run
```bash
cd quant-engine
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Start MongoDB and configure MONGODB_URI
uvicorn app.main:app --reload --port 8000
```
Endpoints: `/health`, `/api/v1/universe`, `/api/v1/report`, `/api/v1/report?refresh=true`, `/api/v1/stocks/{symbol}`.

MongoDB stores daily OHLCV, fundamentals, universe and two horizon recommendation snapshots per stock/candle date. Without MONGODB_URI, persistence is disabled and reported as such.

The scheduler runs weekdays at 18:30 Asia/Kolkata. Run one API process/worker only; disable with ENABLE_DAILY_SCHEDULER=false when using multiple workers. Exchange holidays are not explicitly queried; the job processes the latest available provider candles.

Run tests with `pytest -q`.

The NIFTY constituent CSV may change or deny access; failures are explicit. yfinance is unofficial and its prices/fundamentals may be delayed or incomplete. Replace it with a licensed provider before relying on results. Initial scoring thresholds are experimental and not sector-adjusted or backtested. No order execution.
