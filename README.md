# StockPilot AI
A daily NIFTY 50 research POC: download daily candles, calculate technical indicators, screen swing-trading candidates with transparent rules and view the results in a React dashboard.

## Architecture
- `frontend/`: React + TypeScript + MUI
- `backend/`: Node.js + Express API gateway
- `quant-engine/`: Python + FastAPI market-data and technical-analysis service

## Run locally
Start three terminals.

**1. Quant engine**
```bash
cd quant-engine
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**2. Backend**
```bash
cd backend
npm install
cp .env.example .env
npm run dev
```

**3. Frontend**
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

## Current POC
- NIFTY 50 constituent snapshot
- Daily historical candles fetched with yfinance
- EMA 20/50/200, RSI 14, MACD, ATR 14 and volume ratio
- Experimental rule-based score with BUY CANDIDATE / WATCH / HOLD / WEAK labels
- Searchable dashboard with stock detail and risk factors

## Limitations
The constituent list is a static snapshot and must be reviewed against the official NSE Indices constituent CSV after changes. yfinance is an unofficial data interface; freshness, completeness, adjustments and permitted use are not guaranteed. The score is a heuristic, not a calibrated probability or investment advice. No news/LLM, company fundamentals, backtesting, persistent report history, portfolio risk analysis or order execution is included yet.
