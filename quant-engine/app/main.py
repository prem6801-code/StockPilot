from __future__ import annotations
import logging
from datetime import datetime, timezone
from typing import Any
import pandas as pd
import yfinance as yf
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from app.universe import NIFTY50
from app.analysis import analyse_history

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("stockpilot")
app = FastAPI(title="StockPilot Quant Engine", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"]
)
_cache: dict[str, Any] = {"generated_at": None, "items": None, "errors": []}

def _download_universe(period="1y"):
    tickers = [f"{x['symbol']}.NS" for x in NIFTY50]
    raw = yf.download(
        tickers=tickers, period=period, interval="1d",
        auto_adjust=True, group_by="ticker", threads=True, progress=False
    )
    results, errors = [], []
    for stock in NIFTY50:
        ticker = f"{stock['symbol']}.NS"
        try:
            if raw.empty:
                raise ValueError("Provider returned empty data")
            history = raw[ticker].copy() if isinstance(raw.columns, pd.MultiIndex) else raw.copy()
            if "Close" not in history:
                raise ValueError("Close price missing")
            history = history.dropna(subset=["Close"])
            if history.empty:
                raise ValueError("No usable daily candles")
            results.append(analyse_history(stock, history))
        except Exception as exc:
            logger.warning("%s: %s", stock["symbol"], exc)
            errors.append({"symbol": stock["symbol"], "message": str(exc)})
    return results, errors

def get_report(force=False):
    if _cache["items"] is not None and not force:
        return {
            "generated_at": _cache["generated_at"], "data_mode": "cached_daily_history",
            "constituent_count": len(NIFTY50), "successful_count": len(_cache["items"]),
            "failed_count": len(_cache["errors"]), "items": _cache["items"],
            "errors": _cache["errors"],
            "disclaimer": "Research prototype only. Signals are rule-based screening outputs, not investment advice or guaranteed predictions."
        }
    try:
        items, errors = _download_universe()
    except Exception as exc:
        logger.exception("Market data request failed")
        raise HTTPException(status_code=502, detail=f"Market data provider failed: {exc}") from exc
    if not items:
        raise HTTPException(status_code=502, detail="No NIFTY 50 stock data could be retrieved")
    _cache.update({
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "items": sorted(items, key=lambda row: row["score"], reverse=True),
        "errors": errors
    })
    return get_report()

@app.get("/health")
def health():
    return {"status": "ok", "service": "quant-engine"}

@app.get("/api/v1/universe")
def universe():
    return {"count": len(NIFTY50), "items": NIFTY50}

@app.get("/api/v1/report")
def daily_report(refresh: bool = Query(False)):
    return get_report(force=refresh)

@app.get("/api/v1/stocks/{symbol}")
def stock_detail(symbol: str):
    report = get_report()
    item = next((x for x in report["items"] if x["symbol"].upper() == symbol.upper()), None)
    if item is None:
        raise HTTPException(status_code=404, detail="Stock not found or its data is unavailable")
    return item
