# Binance Futures Order Bot (Assignment)

This project contains a CLI-based bot for Binance USDT-M Futures that supports:

- Market orders (`src/market_orders.py`)
- Limit orders (`src/limit_orders.py`)
- Advanced order examples:
  - OCO emulation (`src/advanced/oco.py`)
  - TWAP strategy (`src/advanced/twap.py`)
  - Grid strategy skeleton (`src/grid_strategy.py`)

## Structure

```
/src
  market_orders.py
  limit_orders.py
  /advanced
    oco.py
    twap.py
  grid_strategy.py
bot.log
report.pdf
README.md
```

## Setup

1. Create a Python virtual environment:

   ```bash
   python -m venv venv
   ./venv/Scripts/activate
   pip install -r requirements.txt
   ```

2. Set API keys as environment variables:

   ```bash
   export BINANCE_API_KEY="your_api_key"
   export BINANCE_API_SECRET="your_api_secret"
   ```

3. Usage examples:
   - Market order:
     ```bash
     python src/market_orders.py BTCUSDT BUY 0.001
     ```
   - Limit order:
     ```bash
     python src/limit_orders.py BTCUSDT SELL 0.001 60000
     ```
   - OCO emulation:
     ```bash
     python src/advanced/oco.py BTCUSDT 0.001 65000 55000
     ```
   - TWAP:
     ```bash
     python src/advanced/twap.py BTCUSDT BUY 0.1 10 60
     ```

## Logging

All actions are logged to `bot.log` as JSON lines with timestamps and event types.

## Notes & Safety

- **Do not run this against a live account without testing**. Use a Binance testnet account or small sizes.
- No API keys are included in the repository. Keep your keys private.
- The advanced modules (OCO/TWAP/Grid) are reference implementations for the assignment. They may require improvements (error handling, rate limit handling, precise exchange info checks) for production use.

## Dependencies

- requests
- (Optional) binance-connector for a more ergonomic client

## Report

See `report.pdf` for a short summary and screenshots.
