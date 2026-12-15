# StockPilot Quant Engine
Daily NIFTY 50 research API using yfinance daily history.

```bash
cd quant-engine
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Windows activation: `.venv\\Scripts\\Activate.ps1`.

Endpoints: `/health`, `/api/v1/universe`, `/api/v1/report`, `/api/v1/report?refresh=true`, `/api/v1/stocks/{symbol}`.

The first report request downloads one year of daily candles for the configured NIFTY 50 snapshot. Results are cached in process memory. This is a prototype, not a persistent daily-report service. yfinance is unofficial; validate data quality, timestamps, adjustments and usage terms. Scores are heuristic screens, not calibrated probabilities or investment advice.
