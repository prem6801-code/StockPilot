from datetime import datetime,timezone
import os
from pymongo import ASCENDING,MongoClient,UpdateOne
class MongoStore:
    """Mongo persistence adapter; disabled when MONGODB_URI is not configured."""
    def __init__(self):
        uri=os.getenv("MONGODB_URI")
        self.client=MongoClient(uri,serverSelectionTimeoutMS=3000) if uri else None
        self.db=self.client[os.getenv("MONGODB_DATABASE","stockpilot")] if self.client else None
        self._indexes_ready=False
    @property
    def enabled(self): return self.db is not None
    def _ensure_indexes(self):
        if not self.enabled or self._indexes_ready: return
        self.db.daily_prices.create_index([("symbol",ASCENDING),("date",ASCENDING)],unique=True)
        self.db.fundamentals.create_index([("symbol",ASCENDING)],unique=True)
        self.db.recommendations.create_index([("symbol",ASCENDING),("as_of",ASCENDING),("horizon",ASCENDING)],unique=True)
        self.db.universe.create_index([("symbol",ASCENDING)],unique=True)
        self._indexes_ready=True
    def ping(self):
        if not self.enabled: return False
        self.client.admin.command("ping"); return True
    def save_universe(self,items):
        if not self.enabled: return
        self._ensure_indexes(); now=datetime.now(timezone.utc)
        ops=[UpdateOne({"symbol":x["symbol"]},{"$set":{**x,"updated_at":now}},upsert=True) for x in items]
        if ops: self.db.universe.bulk_write(ops,ordered=False)
    def save_history(self,histories):
        if not self.enabled: return 0
        self._ensure_indexes(); ops=[]
        for symbol,frame in histories.items():
            for timestamp,row in frame.iterrows():
                values={}
                for field in ("Open","High","Low","Close","Volume"):
                    value=row.get(field)
                    try:
                        import pandas as pd
                        values[field.lower()]=None if pd.isna(value) else float(value)
                    except (TypeError,ValueError): values[field.lower()]=None
                date=timestamp.date().isoformat()
                ops.append(UpdateOne({"symbol":symbol,"date":date},{"$set":{**values,"symbol":symbol,"date":date,"updated_at":datetime.now(timezone.utc)}},upsert=True))
        if ops: self.db.daily_prices.bulk_write(ops,ordered=False)
        return len(ops)
    def get_fundamentals(self,symbol,max_age_days=7):
        if not self.enabled: return None
        record=self.db.fundamentals.find_one({"symbol":symbol},{"_id":0})
        if not record: return None
        fetched=record.get("fetched_at")
        try:
            fetched=datetime.fromisoformat(fetched.replace("Z","+00:00")) if isinstance(fetched,str) else fetched
            if fetched.tzinfo is None: fetched=fetched.replace(tzinfo=timezone.utc)
            return record if (datetime.now(timezone.utc)-fetched).days<max_age_days else None
        except (AttributeError,ValueError,TypeError): return None
    def save_fundamentals(self,symbol,data):
        if not self.enabled: return
        self._ensure_indexes()
        self.db.fundamentals.update_one({"symbol":symbol},{"$set":{**data,"symbol":symbol}},upsert=True)
    def save_recommendations(self,items,as_of):
        if not self.enabled: return 0
        self._ensure_indexes(); ops=[]
        for item in items:
            for horizon in ("short_term","long_term"):
                result=item.get(horizon)
                if result:
                    date=item.get("as_of",as_of)
                    ops.append(UpdateOne({"symbol":item["symbol"],"as_of":date,"horizon":horizon},
                      {"$set":{"symbol":item["symbol"],"name":item.get("name"),"as_of":date,"horizon":horizon,**result,"saved_at":datetime.now(timezone.utc)}},upsert=True))
        if ops: self.db.recommendations.bulk_write(ops,ordered=False)
        return len(ops)
store=MongoStore()
