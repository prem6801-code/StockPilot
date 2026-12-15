# StockPilot AI

A daily NIFTY 50 stock-research POC. It downloads daily historical candles, calculates technical indicators, creates a transparent rule-based screening score, and displays results in a React dashboard.

## Architecture
- `frontend/`: React + TypeScript + MUI
- `backend/`: Node.js + Express API gateway
- `quant-engine/`: Python + FastAPI data and technical analysis service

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

## POC scope
- NIFTY 50 constituent snapshot
- Daily historical candles via yfinance
- EMA 20/50/200, RSI 14, MACD, ATR 14 and volume ratio
- Rule-based score and BUY CANDIDATE / WATCH / HOLD / WEAK labels
- React dashboard, search, refresh and stock detail modal

## Limitations
The list of constituents is a dated snapshot and must be reviewed against the official NSE Indices constituent download after index rebalances. yfinance is an unofficial Yahoo Finance interface and is not an exchange-authorised feed; availability, timeliness, data adjustments and permitted use are not guaranteed. A score is a heuristic, not a calibrated probability, and labels are not investment recommendations. This POC has no fundamentals, news/LLM analysis, backtesting, historical report store, portfolio risk engine or order execution.
