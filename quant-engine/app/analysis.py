from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def _number(value: Any, digits: int = 2):
    if pd.isna(value) or not np.isfinite(float(value)):
        return None
    return round(float(value), digits)


def analyse_history(stock: dict, history: pd.DataFrame) -> dict:
    """Create transparent daily technical indicators and a simple screening score."""
    df = history.copy()
    for column in ["Open", "High", "Low", "Close", "Volume"]:
        if column not in df:
            raise ValueError(f"Missing {column} column")

    close = pd.to_numeric(df["Close"], errors="coerce")
    high = pd.to_numeric(df["High"], errors="coerce")
    low = pd.to_numeric(df["Low"], errors="coerce")
    volume = pd.to_numeric(df["Volume"], errors="coerce").fillna(0)

    ema20 = close.ewm(span=20, adjust=False).mean()
    ema50 = close.ewm(span=50, adjust=False).mean()
    ema200 = close.ewm(span=200, adjust=False).mean()

    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / 14, min_periods=14, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / 14, min_periods=14, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))

    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    macd_signal = macd.ewm(span=9, adjust=False).mean()

    previous_close = close.shift(1)
    true_range = pd.concat([
        high - low,
        (high - previous_close).abs(),
        (low - previous_close).abs(),
    ], axis=1).max(axis=1)
    atr = true_range.rolling(14).mean()

    average_volume = volume.rolling(20).mean()

    latest = df.index[-1]
    price = close.loc[latest]
    latest_ema20 = ema20.loc[latest]
    latest_ema50 = ema50.loc[latest]
    latest_ema200 = ema200.loc[latest]
    latest_rsi = rsi.loc[latest]
    latest_macd = macd.loc[latest]
    latest_macd_signal = macd_signal.loc[latest]
    latest_atr = atr.loc[latest]
    latest_avg_volume = average_volume.loc[latest]
    latest_volume = volume.loc[latest]

    score = 0
    reasons: list[str] = []
    risks: list[str] = []

    # Trend (40 points)
    if pd.notna(latest_ema200) and price > latest_ema200:
        score += 20
        reasons.append("Close is above the 200-day EMA")
    else:
        risks.append("Close is not above the 200-day EMA")

    if pd.notna(latest_ema50) and pd.notna(latest_ema200) and latest_ema50 > latest_ema200:
        score += 20
        reasons.append("50-day EMA is above the 200-day EMA")
    else:
        risks.append("Medium-term trend confirmation is missing")

    # Momentum (30 points)
    if pd.notna(latest_rsi) and 50 <= latest_rsi <= 65:
        score += 15
        reasons.append("RSI is in the 50–65 momentum range")
    elif pd.notna(latest_rsi) and 65 < latest_rsi <= 70:
        score += 8
        reasons.append("RSI shows positive but stronger momentum")
    elif pd.notna(latest_rsi) and latest_rsi > 70:
        risks.append("RSI is above 70; momentum may be extended")
    else:
        risks.append("RSI momentum confirmation is absent")

    if pd.notna(latest_macd) and pd.notna(latest_macd_signal) and latest_macd > latest_macd_signal:
        score += 15
        reasons.append("MACD is above its signal line")
    else:
        risks.append("MACD bullish confirmation is absent")

    # Volume (15 points)
    volume_ratio = latest_volume / latest_avg_volume if pd.notna(latest_avg_volume) and latest_avg_volume > 0 else np.nan
    if pd.notna(volume_ratio) and volume_ratio >= 1.2:
        score += 15
        reasons.append("Volume is at least 1.2x its 20-day average")
    else:
        risks.append("Volume expansion is not confirmed")

    # Short trend (15 points)
    if pd.notna(latest_ema20) and price > latest_ema20:
        score += 15
        reasons.append("Close is above the 20-day EMA")
    else:
        risks.append("Close is below the 20-day EMA")

    if score >= 75:
        signal = "BUY_CANDIDATE"
    elif score >= 55:
        signal = "WATCH"
    elif score >= 35:
        signal = "HOLD / NEUTRAL"
    else:
        signal = "WEAK"

    if len(df) < 200:
        risks.append("Less than 200 daily candles; long-term EMA may be immature")

    date_value = pd.Timestamp(latest)
    if date_value.tzinfo is not None:
        date_value = date_value.tz_convert("Asia/Kolkata")

    return {
        "symbol": stock["symbol"],
        "name": stock["name"],
        "sector": stock["sector"],
        "price": _number(price),
        "change_pct": _number((close.iloc[-1] / close.iloc[-2] - 1) * 100) if len(close) > 1 and close.iloc[-2] else None,
        "as_of": date_value.strftime("%Y-%m-%d"),
        "score": score,
        "signal": signal,
        "indicators": {
            "ema20": _number(latest_ema20),
            "ema50": _number(latest_ema50),
            "ema200": _number(latest_ema200),
            "rsi14": _number(latest_rsi),
            "macd": _number(latest_macd),
            "macd_signal": _number(latest_macd_signal),
            "atr14": _number(latest_atr),
            "volume": _number(latest_volume, 0),
            "average_volume20": _number(latest_avg_volume, 0),
            "volume_ratio": _number(volume_ratio),
        },
        "reasons": reasons,
        "risks": risks,
        "methodology": "Rule-based technical screening score out of 100. Not a calibrated probability.",
    }
