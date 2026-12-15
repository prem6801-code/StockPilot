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

app = FastAPI(
    title="StockPilot Quant Engine",
    version="0.1.0",
    description="Daily NIFTY 50 market research prototype. No order execution."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_cache: dict[str, Any] = {"generated_at": None, "items": None, "errors": []}


def _download_universe(period: str = "1y") -> tuple[list[dict], list[dict]]:
    tickers = [f"{item['symbol']}.NS" for item in NIFTY50]
    logger.info("Downloading daily candles for %d NIFTY 50 symbols", len(tickers))
    raw = yf.download(
        tickers=tickers,
        period=period,
        interval="1d",
        auto_adjust=True,
        group_by="ticker",
        threads=True,
        progress=False,
    )
    results: list[dict] = []
    errors: list[dict] = []

    for item in NIFTY50:
        symbol = item["symbol"]
        ticker = f"{symbol}.NS"
        try:
            if raw.empty:
                raise ValueError("Provider returned an empty dataset")
            if isinstance(raw.columns, pd.MultiIndex):
                if ticker not in raw.columns.get_level_values(0):
                    raise ValueError("Ticker missing from provider response")
                history = raw[ticker].copy()
            else:
                history = raw.copy()

            history = history.dropna(subset=["Close"])
            if history.empty:
                raise ValueError("No usable daily candles")
            results.append(analyse_history(item, history))
        except Exception as exc:
            logger.warning("Could not analyse %s: %s", symbol, exc)
            errors.append({"symbol": symbol, "message": str(exc)})

    return results, errors


def get_report(force: bool = False) -> dict:
    if _cache["items"] is not None and not force:
        return {
            "generated_at": _cache["generated_at"],
            "data_mode": "cached_daily_history",
            "constituent_count": len(NIFTY50),
            "successful_count": len(_cache["items"]),
            "failed_count": len(_cache["errors"]),
            "items": _cache["items"],
            "errors": _cache["errors"],
            "disclaimer": "Research prototype only. Signals are rule-based screening outputs, not investment advice or guaranteed predictions.",
        }

    try:
        items, errors = _download_universe()
    except Exception as exc:
        logger.exception("Market data request failed")
        raise HTTPException(status_code=502, detail=f"Market data provider failed: {exc}") from exc

    if not items:
        raise HTTPException(status_code=502, detail="No NIFTY 50 stock data could be retrieved.")

    _cache.update({
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "items": sorted(items, key=lambda row: row["score"], reverse=True),
        "errors": errors,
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
    match = next((row for row in report["items"] if row["symbol"].upper() == symbol.upper()), None)
    if match is None:
        raise HTTPException(status_code=404, detail="Stock not found in the current NIFTY 50 universe or data unavailable.")
    return match
