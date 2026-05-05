import pytest
from trading_system.core.base import Order, OrderSide, OrderType, AssetClass, OrderStatus
from trading_system.brokers.paper_broker import PaperBroker
from trading_system.data.alpaca_data import MockDataSource

def test_paper_broker_initialization():
    broker = PaperBroker(initial_balance=50000)
    balance = broker.get_account_balance()
    assert balance['cash'] == 50000
    assert balance['equity'] == 50000

def test_paper_broker_market_buy():
    data = MockDataSource(prices={"AAPL": 150.0})
    broker = PaperBroker(initial_balance=10000, data_source=data, commission_pct=0, slippage_pct=0)

    order = Order("AAPL", 10, OrderSide.BUY, OrderType.MARKET)
    broker.submit_order(order)

    assert order.status == OrderStatus.FILLED
    assert order.filled_avg_price == 150.0

    balance = broker.get_account_balance()
    assert balance['cash'] == 10000 - (150.0 * 10)

    positions = broker.get_positions()
    assert len(positions) == 1
    assert positions[0].symbol == "AAPL"
    assert positions[0].qty == 10
    assert positions[0].asset_class == AssetClass.STOCK

def test_paper_broker_short_selling():
    data = MockDataSource(prices={"AAPL": 100.0})
    broker = PaperBroker(initial_balance=10000, data_source=data, commission_pct=0, slippage_pct=0)

    # Short sell 10 shares
    order = Order("AAPL", 10, OrderSide.SELL, OrderType.MARKET)
    broker.submit_order(order)

    assert order.status == OrderStatus.FILLED
    positions = broker.get_positions()
    assert positions[0].qty == -10
    assert broker.cash == 10000 + (100.0 * 10)

def test_paper_broker_limit_order():
    data = MockDataSource(prices={"AAPL": 160.0})
    broker = PaperBroker(initial_balance=10000, data_source=data)

    # Limit price is 150, current price is 160. Should stay pending.
    order = Order("AAPL", 10, OrderSide.BUY, OrderType.LIMIT, limit_price=150.0)
    broker.submit_order(order)

    assert order.status == OrderStatus.PENDING
    assert len(broker.pending_orders) == 1

    # Change price to 145. Update should fill it.
    data.prices["AAPL"] = 145.0
    broker.update()

    assert order.status == OrderStatus.FILLED
    assert order.filled_avg_price <= 150.0

def test_paper_broker_slippage_and_commission():
    data = MockDataSource(prices={"AAPL": 100.0})
    broker = PaperBroker(
        initial_balance=10000,
        data_source=data,
        commission_pct=0.01, # 1%
        slippage_pct=0.01    # 1%
    )

    order = Order("AAPL", 10, OrderSide.BUY, OrderType.MARKET)
    broker.submit_order(order)

    # Price 100 + 1% slippage = 101.
    # Total cost = (101 * 10) + 1% commission = 1010 + 10.1 = 1020.1
    assert order.filled_avg_price == 101.0
    assert broker.cash == 10000 - 1020.1
