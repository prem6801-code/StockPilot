from abc import ABC, abstractmethod
import pandas as pd
class MarketDataProvider(ABC):
    @abstractmethod
    def get_history(self,symbols:list[str],period:str="2y")->dict[str,pd.DataFrame]: raise NotImplementedError
    @abstractmethod
    def get_fundamentals(self,symbol:str)->dict: raise NotImplementedError
