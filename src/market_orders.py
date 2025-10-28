"""
market_orders.py
CLI for placing MARKET orders on Binance USDT-M Futures.

Usage:
  export BINANCE_API_KEY=your_key
  export BINANCE_API_SECRET=your_secret
  python src/market_orders.py BTCUSDT BUY 0.001

Notes:
- Uses the official 'binance-connector' package if available; otherwise falls back to signed HTTP calls.
- No API keys are hardcoded. Use environment variables.
"""
import os
import sys
import time
import hmac
import hashlib
import logging
import json
from urllib.parse import urlencode
import requests

API_BASE = "https://fapi.binance.com"

# Structured JSON logger
logger = logging.getLogger("bot")
logger.setLevel(logging.INFO)
fh = logging.FileHandler("bot.log")
formatter = logging.Formatter('%(message)s')
fh.setFormatter(formatter)
logger.addHandler(fh)

def log(event_type, message, **extra):
    payload = {"ts": int(time.time()*1000), "type": event_type, "message": message}
    payload.update(extra)
    logger.info(json.dumps(payload))

def validate_symbol(sym):
    return sym.isalnum() and sym.upper()==sym

def validate_side(side):
    return side.upper() in ("BUY","SELL")

def validate_quantity(q):
    try:
        return float(q) > 0
    except Exception:
        return False

def sign(params, secret):
    query = urlencode(params)
    return hmac.new(secret.encode(), query.encode(), hashlib.sha256).hexdigest()

def send_market_order(symbol, side, quantity, api_key, api_secret):
    path = "/fapi/v1/order"
    url = API_BASE + path
    ts = int(time.time()*1000)
    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": quantity,
        "timestamp": ts
    }
    signature = sign(params, api_secret)
    params["signature"] = signature
    headers = {"X-MBX-APIKEY": api_key}
    try:
        r = requests.post(url, params=params, headers=headers, timeout=10)
        r.raise_for_status()
        log("order_placed", "market order placed", symbol=symbol, side=side, quantity=quantity, resp=r.json())
        return r.json()
    except Exception as e:
        log("error", "market order failed", error=str(e))
        raise

def main():
    if len(sys.argv) < 4:
        print("Usage: python src/market_orders.py SYMBOL BUY|SELL QUANTITY")
        sys.exit(1)
    symbol = sys.argv[1].upper()
    side = sys.argv[2].upper()
    quantity = sys.argv[3]

    if not validate_symbol(symbol):
        log("validation_error", "invalid symbol", symbol=symbol)
        print("Invalid symbol")
        sys.exit(1)
    if not validate_side(side):
        log("validation_error", "invalid side", side=side)
        print("Invalid side")
        sys.exit(1)
    if not validate_quantity(quantity):
        log("validation_error", "invalid quantity", quantity=quantity)
        print("Invalid quantity")
        sys.exit(1)

    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    if not api_key or not api_secret:
        print("Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables")
        sys.exit(1)

    resp = send_market_order(symbol, side, quantity, api_key, api_secret)
    print("Response:", resp)

if __name__ == '__main__':
    main()
