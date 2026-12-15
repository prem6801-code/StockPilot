# StockPilot Quant Engine

Daily NIFTY 50 research API using yfinance historical daily candles.

## Setup

```bash
cd quant-engine
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Windows PowerShell activation: `.venv\\Scripts\\Activate.ps1`.

## Endpoints

- `GET /health`
- `GET /api/v1/universe`
- `GET /api/v1/report`
- `GET /api/v1/report?refresh=true`
- `GET /api/v1/stocks/{symbol}`

The first report request downloads a year of daily candles for the current hard-coded NIFTY 50 snapshot; results are cached in process memory. For a daily production report, persist snapshots and schedule refreshes after verified market-data availability.

## Important

The constituent list is a snapshot, not dynamically retrieved from NSE. Verify it against the official current constituent file and update it periodically. yfinance is an unofficial interface; availability, timestamps, adjustments and usage terms are not guaranteed. The score is an experimental heuristic, not a probability or investment recommendation.
