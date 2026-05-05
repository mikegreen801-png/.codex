import os
from typing import List, Dict, Optional
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest, LimitOrderRequest, StopOrderRequest
from alpaca.trading.enums import OrderSide as AlpacaOrderSide, OrderType as AlpacaOrderType, TimeInForce
from ..core.base import Broker, Order, Position, OrderStatus, OrderType, OrderSide, AssetClass

class AlpacaBroker(Broker):
    def __init__(self, api_key: str, secret_key: str, paper: bool = True):
        self.client = TradingClient(api_key, secret_key, paper=paper)
        self.paper = paper

    def submit_order(self, order: Order) -> Order:
        side = AlpacaOrderSide.BUY if order.side == OrderSide.BUY else AlpacaOrderSide.SELL

        if order.order_type == OrderType.MARKET:
            req = MarketOrderRequest(
                symbol=order.symbol,
                qty=order.qty,
                side=side,
                time_in_force=TimeInForce.GTC
            )
        elif order.order_type == OrderType.LIMIT:
            req = LimitOrderRequest(
                symbol=order.symbol,
                qty=order.qty,
                side=side,
                limit_price=order.limit_price,
                time_in_force=TimeInForce.GTC
            )
        elif order.order_type == OrderType.STOP:
            req = StopOrderRequest(
                symbol=order.symbol,
                qty=order.qty,
                side=side,
                stop_price=order.stop_price,
                time_in_force=TimeInForce.GTC
            )
        else:
            raise ValueError(f"Unsupported order type: {order.order_type}")

        alpaca_order = self.client.submit_order(order_data=req)
        order.id = str(alpaca_order.id)
        return order

    def get_positions(self) -> List[Position]:
        alpaca_positions = self.client.get_all_positions()
        return [
            Position(
                symbol=p.symbol,
                qty=float(p.qty),
                entry_price=float(p.avg_entry_price)
            ) for p in alpaca_positions
        ]

    def get_account_balance(self) -> Dict[str, float]:
        account = self.client.get_account()
        return {
            "cash": float(account.cash),
            "equity": float(account.equity),
            "buying_power": float(account.buying_power),
            "pnl": float(account.equity) - float(account.last_equity) # Daily PnL example
        }
