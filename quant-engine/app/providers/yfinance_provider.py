import logging
import pandas as pd
import yfinance as yf
from app.providers.base import MarketDataProvider
logger=logging.getLogger("stockpilot.providers.yfinance")
class YFinanceProvider(MarketDataProvider):
    """Unofficial Yahoo Finance adapter; replace with a licensed provider when available."""
    def get_history(self,symbols:list[str],period:str="2y")->dict[str,pd.DataFrame]:
        tickers=[f"{s}.NS" for s in symbols]
        raw=yf.download(tickers=tickers,period=period,interval="1d",auto_adjust=True,group_by="ticker",threads=True,progress=False) if tickers else pd.DataFrame()
        output={}
        if raw.empty: return output
        for symbol,ticker in zip(symbols,tickers):
            try:
                if isinstance(raw.columns,pd.MultiIndex):
                    first,second=raw.columns.get_level_values(0),raw.columns.get_level_values(1)
                    if ticker in first: frame=raw[ticker].copy()
                    elif ticker in second: frame=raw.xs(ticker,axis=1,level=1).copy()
                    else: continue
                elif len(symbols)==1: frame=raw.copy()
                else: continue
                if "Close" in frame:
                    frame=frame.dropna(subset=["Close"])
                    if not frame.empty: output[symbol]=frame
            except (KeyError,ValueError,TypeError) as exc: logger.warning("Could not extract %s: %s",symbol,exc)
        return output
    def get_fundamentals(self,symbol:str)->dict:
        info=yf.Ticker(f"{symbol}.NS").info or {}
        mapping={"market_cap":"marketCap","trailing_pe":"trailingPE","forward_pe":"forwardPE","price_to_book":"priceToBook",
          "enterprise_to_ebitda":"enterpriseToEbitda","return_on_equity":"returnOnEquity","return_on_assets":"returnOnAssets",
          "profit_margin":"profitMargins","operating_margin":"operatingMargins","revenue_growth":"revenueGrowth",
          "earnings_growth":"earningsGrowth","debt_to_equity":"debtToEquity","free_cash_flow":"freeCashflow",
          "total_revenue":"totalRevenue","ebitda":"ebitda","sector":"sector","industry":"industry","currency":"currency","long_name":"longName"}
        result={target:info.get(source) for target,source in mapping.items()}
        result.update({"provider":"yfinance","symbol":symbol,"fetched_at":pd.Timestamp.now(tz="UTC").isoformat()})
        return result
