# StockPilot

Personal Indian-equity research workspace for daily NIFTY 500 discovery and separate short-term/long-term stock screening. No automated order execution.

- `frontend/`: React + TypeScript + MUI white-mode dashboard
- `backend/`: Node.js + Express API gateway
- `quant-engine/`: Python + FastAPI data, analysis and recommendation services
- MongoDB: daily candles, fundamentals, universe and recommendation snapshots

See component READMEs and `quant-engine/.env.example` for local setup.

Current capabilities: dynamic NIFTY 500 constituent loading, pluggable provider contract with yfinance adapter, optional MongoDB persistence, reusable technical indicators, separate short-/long-term scoring, weekday end-of-day scheduler, and dual-horizon dashboard.

yfinance is unofficial and thresholds are experimental. Verify data freshness, provider licensing, corporate actions and financial statements independently. Scores are not calibrated probabilities or personalized investment advice.
