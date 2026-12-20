import os
from app.providers.yfinance_provider import YFinanceProvider
def get_market_data_provider():
    name=os.getenv("MARKET_DATA_PROVIDER","yfinance").lower()
    if name=="yfinance": return YFinanceProvider()
    raise ValueError(f"Unsupported MARKET_DATA_PROVIDER: {name}")
