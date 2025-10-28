"""
grid_strategy.py
Basic grid trading skeleton: creates buy/sell limit orders across a price range.

This is a strategy skeleton for assignment/demo purposes.
"""
import time
import hmac
import hashlib
import json
import logging
from urllib.parse import urlencode
import requests

API_BASE = "https://fapi.binance.com"
logger = logging.getLogger("bot")
logger.setLevel(logging.INFO)
fh = logging.FileHandler("bot.log")
fh.setFormatter(logging.Formatter('%(message)s'))
logger.addHandler(fh)

def log(et, msg, **k):
    payload = {"ts": int(time.time()*1000), "type": et, "message": msg}
    payload.update(k)
    logger.info(json.dumps(payload))

def sign(params, secret):
    query = urlencode(params)
    return hmac.new(secret.encode(), query.encode(), hashlib.sha256).hexdigest()

def create_grid(symbol, low, high, levels, qty_per_level, api_key, api_secret):
    step = (high - low)/ (levels-1)
    orders = []
    for i in range(levels):
        price = low + step*i
        params = {"symbol": symbol, "side": "BUY" if i < levels/2 else "SELL", "type": "LIMIT",
                  "timeInForce":"GTC", "quantity": qty_per_level, "price": str(round(price,2)), "timestamp": int(time.time()*1000)}
        params["signature"] = sign(params, api_secret)
        r = requests.post(API_BASE + "/fapi/v1/order", params=params, headers={"X-MBX-APIKEY": api_key}, timeout=10)
        r.raise_for_status()
        orders.append(r.json())
        log("grid_order_placed", "placed grid order", order=orders[-1])
    return orders

if __name__ == "__main__":
    print("This file provides create_grid() to programmatically place grid orders.")
