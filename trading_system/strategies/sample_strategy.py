import time
from ..core.base import Broker, DataSource, Order, OrderSide, OrderType, AssetClass

class SimpleMovingAverageStrategy:
    def __init__(self, broker: Broker, data_source: DataSource, symbol: str, fast_period: int = 5, slow_period: int = 20):
        self.broker = broker
        self.data_source = data_source
        self.symbol = symbol
        self.fast_period = fast_period
        self.slow_period = slow_period
        self.prices = []

    def run_iteration(self):
        # In a real strategy, we'd fetch historical bars.
        # For this demo, we'll simulate collecting prices.
        current_price = self.data_source.get_latest_price(self.symbol, AssetClass.STOCK)
        self.prices.append(current_price)

        if len(self.prices) > self.slow_period:
            fast_ma = sum(self.prices[-self.fast_period:]) / self.fast_period
            slow_ma = sum(self.prices[-self.slow_period:]) / self.slow_period

            positions = self.broker.get_positions()
            has_position = any(p.symbol == self.symbol for p in positions)

            if fast_ma > slow_ma and not has_position:
                print(f"Strategy: Golden Cross! Buying {self.symbol}")
                order = Order(self.symbol, 10, OrderSide.BUY, OrderType.MARKET)
                self.broker.submit_order(order)
            elif fast_ma < slow_ma and has_position:
                print(f"Strategy: Death Cross! Selling {self.symbol}")
                order = Order(self.symbol, 10, OrderSide.SELL, OrderType.MARKET)
                self.broker.submit_order(order)
