from app.indicators import calculate_indicators
def analyse_technical(stock:dict,history)->dict:
    result=calculate_indicators(history); ind=result["indicators"]; price=result["price"]
    score,reasons,risks=0,[],[]
    if ind["ema200"] is not None and price>ind["ema200"]: score+=20; reasons.append("Price is above the 200-day EMA")
    else: risks.append("Price is not above the 200-day EMA or history is insufficient")
    if ind["ema50"] is not None and ind["ema200"] is not None and ind["ema50"]>ind["ema200"]: score+=20; reasons.append("50-day EMA is above 200-day EMA")
    else: risks.append("Medium/long-term EMA alignment is not confirmed")
    rsi=ind["rsi14"]
    if rsi is not None and 50<=rsi<=65: score+=15; reasons.append("RSI indicates positive, non-extended momentum")
    elif rsi is not None and 65<rsi<=70: score+=8; reasons.append("RSI is positive but elevated")
    else: risks.append("RSI momentum confirmation is absent or extended")
    if ind["macd"] is not None and ind["macd_signal"] is not None and ind["macd"]>ind["macd_signal"]: score+=15; reasons.append("MACD is above its signal line")
    else: risks.append("MACD bullish confirmation is absent")
    if ind["volume_ratio"] is not None and ind["volume_ratio"]>=1.2: score+=15; reasons.append("Volume is at least 1.2x its 20-day average")
    else: risks.append("Volume expansion is not confirmed")
    if ind["ema20"] is not None and price>ind["ema20"]: score+=15; reasons.append("Price is above the 20-day EMA")
    else: risks.append("Price is below the 20-day EMA")
    if result["history_length"]<200: risks.append("Fewer than 200 daily candles; long-term trend is immature")
    return {**result,"score":score,"reasons":reasons,"risks":risks,"methodology":"Experimental technical screening score; not a calibrated probability."}
