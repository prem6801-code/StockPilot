import numpy as np
import pandas as pd
def safe_number(value,digits=2):
    try:
        if pd.isna(value) or not np.isfinite(float(value)): return None
        return round(float(value),digits)
    except (TypeError,ValueError): return None
def calculate_indicators(history:pd.DataFrame)->dict:
    df=history.dropna(subset=["Close"]).copy()
    if df.empty: raise ValueError("No valid closing prices")
    close=pd.to_numeric(df["Close"],errors="coerce")
    high=pd.to_numeric(df["High"],errors="coerce"); low=pd.to_numeric(df["Low"],errors="coerce")
    volume=pd.to_numeric(df["Volume"],errors="coerce").fillna(0)
    ema20,ema50,ema200=(close.ewm(span=n,adjust=False).mean() for n in (20,50,200))
    delta=close.diff(); gain=delta.clip(lower=0).ewm(alpha=1/14,min_periods=14,adjust=False).mean()
    loss=(-delta.clip(upper=0)).ewm(alpha=1/14,min_periods=14,adjust=False).mean()
    rs=gain/loss.replace(0,np.nan)
    rsi=100-100/(1+rs)
    rsi=rsi.mask((loss==0)&(gain>0),100).mask((loss==0)&(gain==0),50)
    macd=close.ewm(span=12,adjust=False).mean()-close.ewm(span=26,adjust=False).mean()
    macd_signal=macd.ewm(span=9,adjust=False).mean(); prev=close.shift(1)
    tr=pd.concat([high-low,(high-prev).abs(),(low-prev).abs()],axis=1).max(axis=1)
    atr=tr.rolling(14).mean(); avg_volume=volume.rolling(20).mean()
    price=close.iloc[-1]; change=(price/close.iloc[-2]-1)*100 if len(close)>1 and close.iloc[-2] else np.nan
    vr=volume.iloc[-1]/avg_volume.iloc[-1] if avg_volume.iloc[-1]>0 else np.nan
    date=pd.Timestamp(close.index[-1])
    if date.tzinfo is not None: date=date.tz_convert("Asia/Kolkata")
    return {"price":safe_number(price),"change_pct":safe_number(change),"as_of":date.strftime("%Y-%m-%d"),"history_length":len(df),
      "indicators":{"ema20":safe_number(ema20.iloc[-1]),"ema50":safe_number(ema50.iloc[-1]),"ema200":safe_number(ema200.iloc[-1]),
       "rsi14":safe_number(rsi.iloc[-1]),"macd":safe_number(macd.iloc[-1]),"macd_signal":safe_number(macd_signal.iloc[-1]),
       "atr14":safe_number(atr.iloc[-1]),"volume":safe_number(volume.iloc[-1],0),"average_volume20":safe_number(avg_volume.iloc[-1],0),"volume_ratio":safe_number(vr)}}
