import os
import click
from dotenv import load_dotenv
from trading_system.brokers.paper_broker import PaperBroker
from trading_system.brokers.alpaca_broker import AlpacaBroker
from trading_system.data.alpaca_data import AlpacaDataSource, MockDataSource
from trading_system.cli.interactive import interactive_shell
from trading_system.cli.dashboard import run_automated_strategy
from trading_system.strategies.sample_strategy import SimpleMovingAverageStrategy

load_dotenv()

@click.command()
@click.option('--mode', type=click.Choice(['paper', 'alpaca']), default='paper', help='Trading mode')
@click.option('--run-type', type=click.Choice(['interactive', 'automated']), default='interactive', help='How to run the system')
@click.option('--api-key', envvar='ALPACA_API_KEY', help='Alpaca API Key')
@click.option('--secret-key', envvar='ALPACA_SECRET_KEY', help='Alpaca Secret Key')
def main(mode, run_type, api_key, secret_key):
    """Jules Trading System Demo"""

    if mode == 'alpaca':
        if not api_key or not secret_key:
            click.echo("Error: Alpaca API keys are required for alpaca mode.")
            return
        broker = AlpacaBroker(api_key, secret_key, paper=True)
        data_source = AlpacaDataSource(api_key, secret_key)
        click.echo("Using Alpaca Paper Trading...")
    else:
        # Paper Simulator
        data_source = MockDataSource()
        broker = PaperBroker(initial_balance=100000, data_source=data_source)
        click.echo("Using Local Paper Simulator...")

    if run_type == 'interactive':
        # Wrap interactive shell to periodically update broker
        interactive_shell(broker)
    else:
        # Automated Strategy
        strategy = SimpleMovingAverageStrategy(broker, data_source, "AAPL")
        run_automated_strategy(broker, strategy, data_source)

if __name__ == '__main__':
    main()
