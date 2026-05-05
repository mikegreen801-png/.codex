import click
from rich.console import Console
from rich.table import Table
from ..core.base import Order, OrderSide, OrderType, AssetClass

console = Console()

def display_account(broker):
    balance = broker.get_account_balance()
    table = Table(title="Account Summary")
    table.add_column("Field", style="cyan")
    table.add_column("Value", style="green")

    for k, v in balance.items():
        table.add_row(k.replace('_', ' ').title(), f"${v:,.2f}")

    console.print(table)

def display_positions(broker):
    positions = broker.get_positions()
    table = Table(title="Open Positions")
    table.add_column("Symbol", style="cyan")
    table.add_column("Qty", style="magenta")
    table.add_column("Entry Price", style="green")

    for p in positions:
        table.add_row(p.symbol, str(p.qty), f"${p.entry_price:,.2f}")

    console.print(table)

def interactive_shell(broker):
    console.print("[bold blue]Interactive Trading Shell Started[/bold blue]")
    while True:
        broker.update()  # Process any pending limit/stop orders
        console.print("\n1. View Account\n2. View Positions\n3. Place Buy Order\n4. Place Sell Order\n5. Exit")
        choice = click.prompt("Select an option", type=int)

        if choice == 1:
            display_account(broker)
        elif choice == 2:
            display_positions(broker)
        elif choice == 3 or choice == 4:
            symbol = click.prompt("Symbol (e.g. AAPL, BTC/USD)")
            qty = click.prompt("Quantity", type=float)
            side = OrderSide.BUY if choice == 3 else OrderSide.SELL
            asset_type = click.prompt("Asset Type (1: Stock, 2: Crypto)", type=int)
            asset_class = AssetClass.STOCK if asset_type == 1 else AssetClass.CRYPTO

            order = Order(symbol, qty, side, OrderType.MARKET, asset_class=asset_class)
            broker.submit_order(order)
            console.print(f"[bold green]Order submitted![/bold green]")
        elif choice == 5:
            break
