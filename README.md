# StockPilot AI

A daily NIFTY 50 stock research POC. The application fetches daily historical candles, computes technical indicators, ranks swing-trading candidates using transparent rules, and presents the results in a React dashboard.

## Architecture

- `backend/`: Node.js + Express gateway and report API
- `quant-engine/`: Python + FastAPI data, indicator, screening and report service
- `frontend/`: React + TypeScript dashboard

## Data and limitations

The first POC uses `yfinance` historical daily data for research and demonstration. It is an unofficial data interface and is not a licensed exchange feed. Data can be delayed, incomplete or unavailable. Verify timestamps and corporate-action adjustments before relying on results. The screener is illustrative research, not investment advice or a prediction of returns. It does not place orders.

## Development

See each application's README for local setup. The frontend proxies `/api` to the Node backend, and Node proxies quantitative endpoints to FastAPI.
