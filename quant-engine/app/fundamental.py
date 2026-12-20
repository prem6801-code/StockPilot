from app.indicators import safe_number
_FIELDS=("market_cap","trailing_pe","forward_pe","price_to_book","enterprise_to_ebitda","return_on_equity","return_on_assets",
"profit_margin","operating_margin","revenue_growth","earnings_growth","debt_to_equity","free_cash_flow","total_revenue","ebitda")
def normalize_fundamentals(raw:dict|None)->dict:
    raw=raw or {}; result={key:safe_number(raw.get(key),4) for key in _FIELDS}
    result.update({key:raw.get(key) for key in ("sector","industry","currency","provider","fetched_at")})
    result["data_available"]=any(result.get(key) is not None for key in _FIELDS)
    return result
