import time
from rich.console import Console
from rich.live import Live
from rich.table import Table
from .interactive import display_account, display_positions

console = Console()

def run_automated_strategy(broker, strategy, data_source, iterations=10, interval=1):
    console.print(f"[bold blue]Starting Automated Strategy: {strategy.__class__.__name__}[/bold blue]")

    with Live(refresh_per_second=1) as live:
        for i in range(iterations):
            # Update broker (process pending orders)
            broker.update()

            # Run strategy logic
            strategy.run_iteration()

            # Build UI
            table = Table(title=f"Strategy Monitor (Iteration {i+1}/{iterations})")
            table.add_column("Symbol")
            table.add_column("Latest Price")

            price = data_source.get_latest_price(strategy.symbol, strategy.symbol)
            table.add_row(strategy.symbol, f"${price:,.2f}")

            live.update(table)
            time.sleep(interval)

    console.print("[bold green]Strategy execution complete.[/bold green]")
    display_account(broker)
    display_positions(broker)
