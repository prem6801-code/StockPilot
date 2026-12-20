from __future__ import annotations
import logging, os, time
from datetime import datetime, timezone
from io import StringIO
import pandas as pd
import requests
logger=logging.getLogger("stockpilot.universe")
DEFAULT_NIFTY500_CSV="https://www.niftyindices.com/IndexConstituent/ind_nifty500list.csv"
_cache={"items":None,"fetched_at":None,"loaded_at":0}
def load_universe(force:bool=False)->list[dict]:
    if _cache["items"] is not None and not force and time.monotonic()-_cache["loaded_at"] < 86400: return _cache["items"]
    url=os.getenv("NIFTY500_CSV_URL",DEFAULT_NIFTY500_CSV)
    response=requests.get(url,timeout=30,headers={"User-Agent":"StockPilot personal research app/1.0"})
    response.raise_for_status()
    frame=pd.read_csv(StringIO(response.content.decode("utf-8-sig")))
    required={"Company Name","Industry","Symbol"}
    missing=required.difference(frame.columns)
    if missing: raise ValueError(f"Constituent CSV missing columns: {sorted(missing)}")
    items=[]
    for row in frame.fillna("").to_dict("records"):
        symbol=str(row["Symbol"]).strip().upper()
        if symbol:
            items.append({"symbol":symbol,"name":str(row["Company Name"]).strip(),
                "sector":str(row["Industry"]).strip() or "Unclassified",
                "series":str(row.get("Series","")).strip(),"isin":str(row.get("ISIN Code","")).strip(),"index":"NIFTY 500"})
    if not items: raise ValueError("NIFTY 500 source returned no constituents")
    _cache.update({"items":items,"fetched_at":datetime.now(timezone.utc).isoformat(),"loaded_at":time.monotonic()})
    logger.info("Loaded %d NIFTY 500 constituents",len(items))
    return items
def universe_metadata():
    return {"index":"NIFTY 500","source":os.getenv("NIFTY500_CSV_URL",DEFAULT_NIFTY500_CSV),"fetched_at":_cache["fetched_at"]}
