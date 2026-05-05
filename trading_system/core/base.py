from abc import ABC, abstractmethod
from enum import Enum
from typing import List, Optional, Dict, Any
from datetime import datetime

class OrderType(Enum):
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"

class OrderSide(Enum):
    BUY = "buy"
    SELL = "sell"

class AssetClass(Enum):
    STOCK = "stock"
    CRYPTO = "crypto"

class OrderStatus(Enum):
    PENDING = "pending"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"

class Order:
    def __init__(
        self,
        symbol: str,
        qty: float,
        side: OrderSide,
        order_type: OrderType,
        limit_price: Optional[float] = None,
        stop_price: Optional[float] = None,
        asset_class: AssetClass = AssetClass.STOCK
    ):
        self.symbol = symbol
        self.qty = qty
        self.side = side
        self.order_type = order_type
        self.limit_price = limit_price
        self.stop_price = stop_price
        self.asset_class = asset_class
        self.status = OrderStatus.PENDING
        self.filled_avg_price: Optional[float] = None
        self.id: Optional[str] = None
        self.created_at = datetime.now()

class Position:
    def __init__(self, symbol: str, qty: float, entry_price: float, asset_class: AssetClass = AssetClass.STOCK):
        self.symbol = symbol
        self.qty = qty
        self.entry_price = entry_price
        self.asset_class = asset_class

class Broker(ABC):
    @abstractmethod
    def submit_order(self, order: Order) -> Order:
        pass

    @abstractmethod
    def get_positions(self) -> List[Position]:
        pass

    @abstractmethod
    def get_account_balance(self) -> Dict[str, float]:
        pass

class DataSource(ABC):
    @abstractmethod
    def get_latest_price(self, symbol: str, asset_class: AssetClass) -> float:
        pass

    @abstractmethod
    def get_historical_data(self, symbol: str, start: datetime, end: datetime, interval: str) -> Any:
        pass
