import uuid
from typing import List, Dict, Optional
from ..core.base import Broker, Order, Position, OrderStatus, OrderType, OrderSide, AssetClass, DataSource

class PaperBroker(Broker):
    def __init__(
        self,
        initial_balance: float = 100000.0,
        data_source: Optional[DataSource] = None,
        commission_pct: float = 0.001,  # 0.1%
        slippage_pct: float = 0.0005,   # 0.05%
        leverage: float = 1.0
    ):
        self.cash = initial_balance
        self.initial_balance = initial_balance
        self.positions: Dict[str, Position] = {}
        self.pending_orders: List[Order] = []
        self.order_history: List[Order] = []
        self.data_source = data_source
        self.commission_pct = commission_pct
        self.slippage_pct = slippage_pct
        self.leverage = leverage

    def set_data_source(self, data_source: DataSource):
        self.data_source = data_source

    def submit_order(self, order: Order) -> Order:
        order.id = str(uuid.uuid4())
        self.pending_orders.append(order)
        # Try to execute immediately if it's a market order
        if order.order_type == OrderType.MARKET:
            self._execute_order(order)
        return order

    def get_positions(self) -> List[Position]:
        return list(self.positions.values())

    def get_account_balance(self) -> Dict[str, float]:
        equity = self.cash
        for symbol, pos in self.positions.items():
            if self.data_source:
                price = self.data_source.get_latest_price(symbol, pos.asset_class)
                equity += pos.qty * price

        return {
            "cash": self.cash,
            "equity": equity,
            "buying_power": (self.cash * self.leverage),
            "pnl": equity - self.initial_balance
        }

    def update(self):
        """Called periodically to process pending orders against new prices."""
        for order in self.pending_orders[:]:
            if order.status == OrderStatus.PENDING:
                self._execute_order(order)

    def _execute_order(self, order: Order):
        if not self.data_source:
            return

        current_price = self.data_source.get_latest_price(order.symbol, order.asset_class)
        if current_price <= 0:
            return

        can_execute = False
        execution_price = current_price

        if order.order_type == OrderType.MARKET:
            can_execute = True
        elif order.order_type == OrderType.LIMIT:
            if order.side == OrderSide.BUY and current_price <= order.limit_price:
                can_execute = True
                execution_price = min(current_price, order.limit_price)
            elif order.side == OrderSide.SELL and current_price >= order.limit_price:
                can_execute = True
                execution_price = max(current_price, order.limit_price)
        elif order.order_type == OrderType.STOP:
            if order.side == OrderSide.BUY and current_price >= order.stop_price:
                can_execute = True
                execution_price = max(current_price, order.stop_price)
            elif order.side == OrderSide.SELL and current_price <= order.stop_price:
                can_execute = True
                execution_price = min(current_price, order.stop_price)

        if can_execute:
            # Apply slippage
            if order.side == OrderSide.BUY:
                execution_price *= (1 + self.slippage_pct)
            else:
                execution_price *= (1 - self.slippage_pct)

            commission = execution_price * order.qty * self.commission_pct

            # Check buying power
            required_power = execution_price * order.qty
            if order.side == OrderSide.BUY:
                required_power += commission

            if (self.get_account_balance()["buying_power"]) < required_power:
                order.status = OrderStatus.REJECTED
                self.pending_orders.remove(order)
                self.order_history.append(order)
                return

            # Execute
            order.status = OrderStatus.FILLED
            order.filled_avg_price = execution_price

            if order.side == OrderSide.BUY:
                self.cash -= (execution_price * order.qty) + commission
                if order.symbol in self.positions:
                    pos = self.positions[order.symbol]
                    new_qty = pos.qty + order.qty
                    # Weighted average entry price
                    if new_qty != 0:
                        new_entry = ((pos.qty * pos.entry_price) + (order.qty * execution_price)) / new_qty
                        pos.qty = new_qty
                        pos.entry_price = new_entry
                    else:
                        del self.positions[order.symbol]
                else:
                    self.positions[order.symbol] = Position(order.symbol, order.qty, execution_price, order.asset_class)
            else:
                # Sell / Short
                self.cash += (execution_price * order.qty) - commission
                if order.symbol in self.positions:
                    pos = self.positions[order.symbol]
                    new_qty = pos.qty - order.qty
                    if new_qty == 0:
                        del self.positions[order.symbol]
                    else:
                        # If we are flipping from long to short or increasing short
                        if pos.qty > 0 and new_qty < 0:
                             pos.entry_price = execution_price # New short entry
                        pos.qty = new_qty
                else:
                    # New short position
                    self.positions[order.symbol] = Position(order.symbol, -order.qty, execution_price, order.asset_class)

            self.pending_orders.remove(order)
            self.order_history.append(order)
