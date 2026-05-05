# Jules Trading System Demo

A demonstration of a modular trading system featuring a high-fidelity Paper Trade Simulator and Alpaca Broker integration for both Stocks and Crypto.

## Features

- **Modular Architecture**: Swap between the local Simulator and Alpaca with a single flag.
- **Paper Trade Simulator**:
    - High-fidelity execution with **Slippage** and **Commission** modeling.
    - Support for **Market, Limit, and Stop** orders.
    - Support for **Long and Short** positions.
    - **Margin/Leverage** simulation.
- **Alpaca Integration**:
    - Native integration using `alpaca-py`.
    - Supports both Stocks and Crypto.
    - Automated authentication via environment variables.
- **Interactive CLI**: A console-based interface to manage your account and place manual trades.
- **Strategy Framework**: Example of an automated SMA Crossover strategy.

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. (Optional) Set up your Alpaca API keys in a `.env` file:
   ```env
   ALPACA_API_KEY=your_api_key
   ALPACA_SECRET_KEY=your_secret_key
   ```

## Usage

### Run the Interactive CLI (Local Simulator)
```bash
python main.py --mode paper
```

### Run the Interactive CLI (Alpaca Paper Trading)
```bash
python main.py --mode alpaca
```

## Project Structure

- `trading_system/core/`: Base interfaces and shared data models.
- `trading_system/brokers/`: Implementations of `PaperBroker` and `AlpacaBroker`.
- `trading_system/data/`: Data source implementations for real-time and mock data.
- `trading_system/strategies/`: Automated trading logic examples.
- `trading_system/cli/`: Interactive console and dashboard components.
- `tests/`: Unit tests for the core logic.

## Demonstrating Jules' Capabilities

This project showcases Jules' ability to:
1. **Architect** a modular software system from scratch.
2. **Integrate** third-party APIs (Alpaca).
3. **Model** complex real-world logic (Slippage, Commissions, Margin).
4. **Develop** user interfaces (Interactive CLI).
5. **Verify** work through automated testing.
