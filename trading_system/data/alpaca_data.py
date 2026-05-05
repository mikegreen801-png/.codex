from datetime import datetime
from typing import Any, Optional
from alpaca.data.historical import StockHistoricalDataClient, CryptoHistoricalDataClient
from alpaca.data.requests import StockLatestQuoteRequest, CryptoLatestQuoteRequest
from ..core.base import DataSource, AssetClass

class AlpacaDataSource(DataSource):
    def __init__(self, api_key: str, secret_key: str):
        self.stock_client = StockHistoricalDataClient(api_key, secret_key)
        self.crypto_client = CryptoHistoricalDataClient(api_key, secret_key)

    def get_latest_price(self, symbol: str, asset_class: Any) -> float:
        try:
            # Handle string or Enum
            asset_type = asset_class
            if hasattr(asset_class, 'value'):
                asset_type = asset_class.value

            if asset_type == AssetClass.STOCK.value or asset_type == "stock":
                req = StockLatestQuoteRequest(symbol_or_symbols=symbol)
                res = self.stock_client.get_stock_latest_quote(req)
                return float(res[symbol].ask_price)
            elif asset_type == AssetClass.CRYPTO.value or asset_type == "crypto":
                req = CryptoLatestQuoteRequest(symbol_or_symbols=symbol)
                res = self.crypto_client.get_crypto_latest_quote(req)
                return float(res[symbol].ask_price)
        except Exception as e:
            print(f"Error fetching price for {symbol}: {e}")
            return 0.0

    def get_historical_data(self, symbol: str, start: datetime, end: datetime, interval: str) -> Any:
        # Implementation for historical data bars can be added here
        pass

class MockDataSource(DataSource):
    """Used for testing and simulation without API keys."""
    def __init__(self, prices: Optional[dict] = None):
        self.prices = prices or {"AAPL": 150.0, "BTC/USD": 50000.0}

    def get_latest_price(self, symbol: str, asset_class: AssetClass) -> float:
        return self.prices.get(symbol, 100.0)

    def get_historical_data(self, symbol: str, start: datetime, end: datetime, interval: str) -> Any:
        return None
