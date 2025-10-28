"""
limit_orders.py
CLI for placing LIMIT orders on Binance USDT-M Futures.

Usage:
  python src/limit_orders.py BTCUSDT BUY 0.001 45000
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

def validate_price(p):
    try:
        return float(p) > 0
    except Exception:
        return False

def sign(params, secret):
    query = urlencode(params)
    return hmac.new(secret.encode(), query.encode(), hashlib.sha256).hexdigest()

def send_limit_order(symbol, side, quantity, price, api_key, api_secret, timeInForce="GTC"):
    path = "/fapi/v1/order"
    url = API_BASE + path
    ts = int(time.time()*1000)
    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "timeInForce": timeInForce,
        "quantity": quantity,
        "price": price,
        "timestamp": ts
    }
    signature = sign(params, api_secret)
    params["signature"] = signature
    headers = {"X-MBX-APIKEY": api_key}
    try:
        r = requests.post(url, params=params, headers=headers, timeout=10)
        r.raise_for_status()
        log("order_placed", "limit order placed", symbol=symbol, side=side, quantity=quantity, price=price, resp=r.json())
        return r.json()
    except Exception as e:
        log("error", "limit order failed", error=str(e))
        raise

def main():
    if len(sys.argv) < 5:
        print("Usage: python src/limit_orders.py SYMBOL BUY|SELL QUANTITY PRICE")
        sys.exit(1)
    symbol = sys.argv[1].upper()
    side = sys.argv[2].upper()
    quantity = sys.argv[3]
    price = sys.argv[4]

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
    if not validate_price(price):
        log("validation_error", "invalid price", price=price)
        print("Invalid price")
        sys.exit(1)

    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    if not api_key or not api_secret:
        print("Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables")
        sys.exit(1)

    resp = send_limit_order(symbol, side, quantity, price, api_key, api_secret)
    print("Response:", resp)

if __name__ == '__main__':
    main()
