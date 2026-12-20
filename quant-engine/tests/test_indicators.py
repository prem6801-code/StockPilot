import pandas as pd
from app.indicators import calculate_indicators
def test_indicators_return_latest_close_and_ema():
    idx=pd.date_range("2024-01-01",periods=260,freq="B")
    close=pd.Series([100+i*.5 for i in range(260)],index=idx)
    frame=pd.DataFrame({"Open":close-.2,"High":close+1,"Low":close-1,"Close":close,"Volume":1000},index=idx)
    result=calculate_indicators(frame)
    assert result["price"]==229.5
    assert result["indicators"]["ema200"] is not None
    assert result["indicators"]["rsi14"] is not None
def test_empty_history_raises():
    try: calculate_indicators(pd.DataFrame({"Close":[]}))
    except ValueError as exc: assert "No valid closing prices" in str(exc)
    else: raise AssertionError("Expected ValueError")
