"""
twap.py
Simple TWAP implementation: splits a large order into n equal market orders over duration seconds.

Usage:
  python src/advanced/twap.py BTCUSDT BUY 0.1 10 60
  (symbol side total_quantity chunks duration_seconds)

This places `chunks` market orders spaced evenly over `duration_seconds`.
"""
import os
import sys
import time
import logging
import json
from urllib.parse import urlencode
import hmac
import hashlib
import requests

API_BASE = "https://fapi.binance.com"
logger = logging.getLogger("bot")
logger.setLevel(logging.INFO)
fh = logging.FileHandler("bot.log")
formatter = logging.Formatter('%(message)s')
fh.setFormatter(formatter)
logger.addHandler(fh)

def log(et, msg, **k):
    payload = {"ts": int(time.time()*1000), "type": et, "message": msg}
    payload.update(k)
    logger.info(json.dumps(payload))

def sign(params, secret):
    query = urlencode(params)
    return hmac.new(secret.encode(), query.encode(), hashlib.sha256).hexdigest()

def send_market_order(symbol, side, quantity, api_key, api_secret):
    path = "/fapi/v1/order"
    url = API_BASE + path
    params = {"symbol": symbol, "side": side, "type": "MARKET", "quantity": quantity, "timestamp": int(time.time()*1000)}
    params["signature"] = sign(params, api_secret)
    headers = {"X-MBX-APIKEY": api_key}
    r = requests.post(url, params=params, headers=headers, timeout=10)
    r.raise_for_status()
    return r.json()

def run_twap(symbol, side, total_qty, chunks, duration, api_key, api_secret):
    total_qty = float(total_qty)
    chunks = int(chunks)
    if chunks <= 0:
        raise ValueError("chunks must be > 0")
    per = total_qty / chunks
    interval = duration / chunks
    log("twap_start", "starting twap", symbol=symbol, total_qty=total_qty, chunks=chunks, duration=duration, per=per, interval=interval)
    results = []
    for i in range(chunks):
        try:
            r = send_market_order(symbol, side, round(per,8), api_key, api_secret)
            results.append(r)
            log("twap_chunk", "chunk executed", index=i+1, resp=r)
        except Exception as e:
            log("error", "twap chunk failed", index=i+1, error=str(e))
        if i < chunks-1:
            time.sleep(interval)
    log("twap_done", "twap complete", executed=len(results))
    return results

if __name__ == "__main__":
    if len(sys.argv) < 6:
        print("Usage: python src/advanced/twap.py SYMBOL BUY|SELL TOTAL_QTY CHUNKS DURATION_SECONDS")
        sys.exit(1)
    symbol = sys.argv[1].upper()
    side = sys.argv[2].upper()
    total_qty = sys.argv[3]
    chunks = sys.argv[4]
    duration = float(sys.argv[5])
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    if not api_key or not api_secret:
        print("Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables")
        sys.exit(1)
    res = run_twap(symbol, side, total_qty, chunks, duration, api_key, api_secret)
    print("TWAP result:", {"executed": len(res)})
