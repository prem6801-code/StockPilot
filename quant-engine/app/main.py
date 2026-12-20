import logging,os
from concurrent.futures import ThreadPoolExecutor,as_completed
from contextlib import asynccontextmanager
from datetime import datetime,timezone,timedelta
from zoneinfo import ZoneInfo
from typing import Any
from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI,HTTPException,Query
from fastapi.middleware.cors import CORSMiddleware
from app.fundamental import normalize_fundamentals
from app.technical import analyse_technical
from app.providers.factory import get_market_data_provider
from app.recommendations.scoring import score_long_term,score_short_term
from app.storage.mongo import store
from app.universe import load_universe,universe_metadata
logging.basicConfig(level=logging.INFO)
logger=logging.getLogger("stockpilot")
_cache:dict[str,Any]={"generated_at":None,"items":None,"errors":[]}
_fundamental_cache={}
scheduler=BackgroundScheduler(timezone=ZoneInfo("Asia/Kolkata"))

def _load_fundamental(symbol,provider):
    now=datetime.now(timezone.utc); cached_mem=_fundamental_cache.get(symbol)
    if cached_mem and (now-cached_mem[0]).days<7: return cached_mem[1]
    cached=store.get_fundamentals(symbol) if store.enabled else None
    if cached:
        value=normalize_fundamentals(cached); _fundamental_cache[symbol]=(now,value); return value
    try:
        raw=provider.get_fundamentals(symbol)
        if store.enabled: store.save_fundamentals(symbol,raw)
        value=normalize_fundamentals(raw); _fundamental_cache[symbol]=(now,value); return value
    except Exception as exc:
        logger.warning("Fundamentals unavailable for %s: %s",symbol,exc)
        return normalize_fundamentals(None)

def _build_report():
    universe=load_universe(); provider=get_market_data_provider()
    symbols=[x["symbol"] for x in universe]
    histories=provider.get_history(symbols,period=os.getenv("PRICE_HISTORY_PERIOD","2y"))
    saved=store.save_history(histories) if store.enabled else 0
    store.save_universe(universe)
    fundamentals={}
    with ThreadPoolExecutor(max_workers=int(os.getenv("FUNDAMENTALS_WORKERS","8"))) as pool:
        futures={pool.submit(_load_fundamental,s,provider):s for s in symbols}
        for future in as_completed(futures):
            symbol=futures[future]
            try: fundamentals[symbol]=future.result()
            except Exception as exc:
                logger.warning("Fundamental lookup failed for %s: %s",symbol,exc)
                fundamentals[symbol]=normalize_fundamentals(None)
    items,errors=[],[]
    for stock in universe:
        symbol=stock["symbol"]; history=histories.get(symbol)
        if history is None or history.empty:
            errors.append({"symbol":symbol,"message":"No usable daily price history returned by provider"}); continue
        try:
            technical=analyse_technical(stock,history)
            short=score_short_term(technical); long=score_long_term(fundamentals.get(symbol,{}),technical)
            items.append({"symbol":symbol,"name":stock["name"],"sector":stock["sector"],
                "price":technical["price"],"change_pct":technical["change_pct"],"as_of":technical["as_of"],
                "score":short["score"],"signal":short["decision"],"indicators":technical["indicators"],
                "reasons":short["reasons"],"risks":short["risks"],"methodology":short["methodology"],
                "technical":technical,"fundamentals":fundamentals.get(symbol,{}),"short_term":short,"long_term":long})
        except Exception as exc:
            logger.exception("Analysis failed for %s",symbol); errors.append({"symbol":symbol,"message":str(exc)})
    return items,errors,saved

def _payload():
    items=_cache["items"] or []
    return {"generated_at":_cache["generated_at"],
        "data_mode":"mongo_persisted_daily_history" if store.enabled else "provider_daily_history_no_mongo",
        "constituent_count":len(load_universe()),"successful_count":len(items),"failed_count":len(_cache["errors"]),
        "saved_candles":_cache.get("saved_candles",0),"storage_enabled":store.enabled,"universe":universe_metadata(),
        "items":items,"errors":_cache["errors"],
        "disclaimer":"Research screening only. Rule-based scores are not calibrated probabilities or personalized investment advice. Verify data and risks independently."}

def get_report(force=False):
    if _cache["items"] is not None and not force:
        try:
            generated=datetime.fromisoformat(_cache["generated_at"])
            if datetime.now(timezone.utc)-generated < timedelta(hours=20):
                return _payload()
        except (TypeError,ValueError):
            pass
    try: items,errors,saved=_build_report()
    except Exception as exc:
        logger.exception("Report generation failed")
        raise HTTPException(status_code=502,detail=f"Market data/universe provider failed: {exc}") from exc
    if not items: raise HTTPException(status_code=502,detail="No stock price data could be retrieved.")
    items.sort(key=lambda x:x["short_term"]["score"],reverse=True)
    _cache.update({"generated_at":datetime.now(timezone.utc).isoformat(),"items":items,"errors":errors,"saved_candles":saved})
    if store.enabled: store.save_recommendations(items,max(x["as_of"] for x in items))
    return _payload()

def run_daily_analysis():
    logger.info("Starting scheduled StockPilot daily analysis")
    try: get_report(force=True)
    except Exception: logger.exception("Scheduled StockPilot analysis failed")

@asynccontextmanager
async def lifespan(_app:FastAPI):
    enabled=os.getenv("ENABLE_DAILY_SCHEDULER","true").lower()=="true"
    if enabled and not scheduler.running:
        scheduler.add_job(run_daily_analysis,"cron",day_of_week="mon-fri",hour=18,minute=30,
          id="daily-stockpilot-analysis",replace_existing=True,max_instances=1,coalesce=True)
        scheduler.start()
        logger.info("Daily scheduler enabled for weekdays 18:30 Asia/Kolkata")
    yield
    if scheduler.running: scheduler.shutdown(wait=False)

app=FastAPI(title="StockPilot Quant Engine",version="0.2.0",
 description="Daily NIFTY 500 personal stock research API. No order execution.",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],
 allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
@app.get("/health")
def health():
    connected=False
    if store.enabled:
        try: connected=store.ping()
        except Exception as exc: logger.warning("MongoDB ping failed: %s",exc)
    return {"status":"ok","service":"quant-engine","mongodb_configured":store.enabled,
      "mongodb_connected":connected,"scheduler_enabled":os.getenv("ENABLE_DAILY_SCHEDULER","true").lower()=="true"}
@app.get("/api/v1/universe")
def universe(refresh:bool=Query(False)):
    try:
        items=load_universe(force=refresh); store.save_universe(items)
        return {"index":"NIFTY 500","count":len(items),"items":items,**universe_metadata()}
    except Exception as exc: raise HTTPException(status_code=502,detail=f"Unable to load NIFTY 500 constituents: {exc}") from exc
@app.get("/api/v1/report")
def daily_report(refresh:bool=Query(False)): return get_report(force=refresh)
@app.get("/api/v1/stocks/{symbol}")
def stock_detail(symbol:str):
    report=get_report()
    match=next((x for x in report["items"] if x["symbol"].upper()==symbol.upper()),None)
    if match is None: raise HTTPException(status_code=404,detail="Stock not found in NIFTY 500 or price data unavailable.")
    return match
