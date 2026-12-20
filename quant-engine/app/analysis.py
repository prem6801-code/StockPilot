"""Backward-compatible wrapper around the reusable technical analysis modules."""
from app.technical import analyse_technical
from app.indicators import safe_number

def analyse_history(stock, history):
    result = analyse_technical(stock, history)
    return {
        "symbol": stock["symbol"], "name": stock["name"], "sector": stock["sector"],
        "price": result["price"], "change_pct": result["change_pct"], "as_of": result["as_of"],
        "score": result["score"],
        "signal": "BUY_CANDIDATE" if result["score"] >= 75 else "WATCH" if result["score"] >= 55 else "HOLD / NEUTRAL" if result["score"] >= 35 else "WEAK",
        "indicators": result["indicators"], "reasons": result["reasons"], "risks": result["risks"],
        "methodology": result["methodology"],
    }
