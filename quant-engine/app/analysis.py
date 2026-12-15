import numpy as np
import pandas as pd

def num(value, digits=2):
    if pd.isna(value) or not np.isfinite(float(value)):
        return None
    return round(float(value), digits)

def analyse_history(stock, history):
    df = history.dropna(subset=["Close"]).copy()
    close = pd.to_numeric(df["Close"], errors="coerce")
    high = pd.to_numeric(df["High"], errors="coerce")
    low = pd.to_numeric(df["Low"], errors="coerce")
    volume = pd.to_numeric(df["Volume"], errors="coerce").fillna(0)
    ema20 = close.ewm(span=20, adjust=False).mean()
    ema50 = close.ewm(span=50, adjust=False).mean()
    ema200 = close.ewm(span=200, adjust=False).mean()
    delta = close.diff()
    gains, losses = delta.clip(lower=0), -delta.clip(upper=0)
    avg_gain = gains.ewm(alpha=1/14, min_periods=14, adjust=False).mean()
    avg_loss = losses.ewm(alpha=1/14, min_periods=14, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - 100 / (1 + rs)
    macd = close.ewm(span=12, adjust=False).mean() - close.ewm(span=26, adjust=False).mean()
    macd_signal = macd.ewm(span=9, adjust=False).mean()
    previous = close.shift(1)
    tr = pd.concat([high-low, (high-previous).abs(), (low-previous).abs()], axis=1).max(axis=1)
    atr = tr.rolling(14).mean()
    avg_volume = volume.rolling(20).mean()
    i = close.index[-1]
    price, e20, e50, e200 = close.loc[i], ema20.loc[i], ema50.loc[i], ema200.loc[i]
    r, m, ms = rsi.loc[i], macd.loc[i], macd_signal.loc[i]
    v, av = volume.loc[i], avg_volume.loc[i]
    vr = v/av if pd.notna(av) and av > 0 else np.nan
    score, reasons, risks = 0, [], []
    if pd.notna(e200) and price > e200:
        score += 20; reasons.append("Close is above 200-day EMA")
    else: risks.append("Close is not above 200-day EMA")
    if pd.notna(e50) and pd.notna(e200) and e50 > e200:
        score += 20; reasons.append("50-day EMA is above 200-day EMA")
    else: risks.append("Medium-term EMA trend is not confirmed")
    if pd.notna(r) and 50 <= r <= 65:
        score += 15; reasons.append("RSI is in 50–65 momentum range")
    elif pd.notna(r) and 65 < r <= 70:
        score += 8; reasons.append("RSI is positive but elevated")
    elif pd.notna(r) and r > 70: risks.append("RSI above 70; momentum may be extended")
    else: risks.append("RSI momentum confirmation is absent")
    if pd.notna(m) and pd.notna(ms) and m > ms:
        score += 15; reasons.append("MACD is above its signal line")
    else: risks.append("MACD bullish confirmation is absent")
    if pd.notna(vr) and vr >= 1.2:
        score += 15; reasons.append("Volume is at least 1.2x its 20-day average")
    else: risks.append("Volume expansion is not confirmed")
    if pd.notna(e20) and price > e20:
        score += 15; reasons.append("Close is above 20-day EMA")
    else: risks.append("Close is below 20-day EMA")
    signal = "BUY_CANDIDATE" if score >= 75 else "WATCH" if score >= 55 else "HOLD / NEUTRAL" if score >= 35 else "WEAK"
    if len(df) < 200: risks.append("Fewer than 200 candles; long-term EMA is immature")
    dt = pd.Timestamp(i)
    if dt.tzinfo is not None: dt = dt.tz_convert("Asia/Kolkata")
    change = (price/close.iloc[-2]-1)*100 if len(close)>1 and close.iloc[-2] else np.nan
    return {
      "symbol":stock["symbol"],"name":stock["name"],"sector":stock["sector"],
      "price":num(price),"change_pct":num(change),"as_of":dt.strftime("%Y-%m-%d"),
      "score":score,"signal":signal,
      "indicators":{"ema20":num(e20),"ema50":num(e50),"ema200":num(e200),"rsi14":num(r),
        "macd":num(m),"macd_signal":num(ms),"atr14":num(atr.loc[i]),"volume":num(v,0),
        "average_volume20":num(av,0),"volume_ratio":num(vr)},
      "reasons":reasons,"risks":risks,
      "methodology":"Experimental rule-based technical score out of 100; not a calibrated probability."
    }
