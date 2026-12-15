# StockPilot Quant Engine
Daily NIFTY 50 research API using yfinance historical daily candles.

```bash
cd quant-engine
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Windows activation: `.venv\\Scripts\\Activate.ps1`.

Endpoints:
- GET /health
- GET /api/v1/universe
- GET /api/v1/report
- GET /api/v1/report?refresh=true
- GET /api/v1/stocks/{symbol}

First report request fetches one year of daily candles for the configured NIFTY 50 snapshot and caches it in process memory. This is a POC, not a production daily report store. yfinance is an unofficial data interface; validate timestamps, adjustment and usage terms before relying on outputs. Signal scores are heuristic screens, not calibrated probabilities or investment advice.
