def score_short_term(technical:dict)->dict:
    ind=technical["indicators"]; score=0
    reasons=list(technical.get("reasons",[])); risks=list(technical.get("risks",[]))
    if ind.get("ema20") is not None and technical["price"]>ind["ema20"]: score+=25
    if ind.get("ema50") is not None and ind.get("ema200") is not None and ind["ema50"]>ind["ema200"]: score+=20
    rsi=ind.get("rsi14")
    if rsi is not None and 50<=rsi<=68: score+=20
    if ind.get("macd") is not None and ind.get("macd_signal") is not None and ind["macd"]>ind["macd_signal"]: score+=15
    if ind.get("volume_ratio") is not None and ind["volume_ratio"]>=1.2: score+=10
    if technical.get("history_length",0)>=200: score+=10
    if rsi is not None and rsi>75: risks.append("Momentum is extended (RSI above 75)")
    decision="AVOID" if score<45 else "WAIT" if score<70 else "BUY_CANDIDATE"
    return {"score":score,"decision":decision,"reasons":reasons,"risks":risks,
      "methodology":"Rule-based short-term technical screen; not a return probability or trade instruction."}

def score_long_term(fundamentals:dict,technical:dict)->dict:
    score,reasons,risks,available=0,[],[],0
    checks=[("revenue_growth",.08,20,"Revenue growth clears the initial screen",False),
      ("earnings_growth",.08,20,"Earnings growth clears the initial screen",False),
      ("return_on_equity",.15,15,"Return on equity is above 15%",False),
      ("profit_margin",.10,10,"Profit margin is above 10%",False),
      ("debt_to_equity",100,15,"Debt-to-equity is within the initial threshold",True),
      ("trailing_pe",35,10,"Trailing P/E is within the initial valuation screen",True)]
    for key,threshold,points,label,lower in checks:
        value=fundamentals.get(key)
        if value is None: risks.append(f"Missing {key.replace('_',' ')} data"); continue
        available+=1
        passed=(0<value<=threshold) if key=="trailing_pe" else (value<=threshold if lower else value>=threshold)
        if passed: score+=points; reasons.append(label)
        else: risks.append(f"{key.replace('_',' ').title()} does not meet the initial screening threshold")
    ema200=technical.get("indicators",{}).get("ema200")
    if ema200 is not None and technical["price"]>ema200: score+=10; reasons.append("Price is above its 200-day EMA")
    else: risks.append("Long-term price trend is not confirmed")
    coverage=round(available/6*100)
    if available<4: risks.append("Insufficient fundamental data coverage for a long-term assessment")
    decision="AVOID" if available<4 or score<45 else "WAIT" if score<70 else "BUY_CANDIDATE"
    return {"score":score,"decision":decision,"coverage_pct":coverage,"reasons":reasons,"risks":risks,
      "methodology":"Experimental fundamental quality and valuation screen; requires sector-aware calibration."}
