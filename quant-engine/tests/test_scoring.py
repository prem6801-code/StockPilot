from app.recommendations.scoring import score_long_term,score_short_term
def test_short_term_score_and_decision():
    t={"price":120,"history_length":250,"indicators":{"ema20":110,"ema50":108,"ema200":100,"rsi14":60,"macd":2,"macd_signal":1,"volume_ratio":1.5},"reasons":[],"risks":[]}
    result=score_short_term(t)
    assert result["score"]==100 and result["decision"]=="BUY_CANDIDATE"
def test_long_term_blocks_missing_fundamentals():
    result=score_long_term({},{"price":100,"indicators":{"ema200":90}})
    assert result["decision"]=="AVOID" and result["coverage_pct"]==0
def test_long_term_scores_complete_fundamentals():
    f={"revenue_growth":.15,"earnings_growth":.2,"return_on_equity":.18,"profit_margin":.15,"debt_to_equity":30,"trailing_pe":25}
    result=score_long_term(f,{"price":120,"indicators":{"ema200":100}})
    assert result["score"]==100 and result["decision"]=="BUY_CANDIDATE"
