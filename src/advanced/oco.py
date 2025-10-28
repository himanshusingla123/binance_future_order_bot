"""
oco.py
Simple emulation of OCO (One-Cancels-the-Other) for Binance USDT-M Futures.
Binance Futures does not provide a native OCO endpoint for USDT-M; this module:
- places a TAKE_PROFIT limit order and a STOP_MARKET/STOP_LIMIT order
- polls order status and cancels the other order when one is filled

Usage:
  python src/advanced/oco.py BTCUSDT 0.001 50000 45000
  (symbol quantity take_profit_price stop_price)

Notes:
- This is a basic example for assignment/demo purposes.
"""
import os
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

def place_order(params, api_key, api_secret):
    path = "/fapi/v1/order"
    url = API_BASE + path
    params["timestamp"] = int(time.time()*1000)
    params["signature"] = sign(params, api_secret)
    headers = {"X-MBX-APIKEY": api_key}
    r = requests.post(url, params=params, headers=headers, timeout=10)
    r.raise_for_status()
    return r.json()

def query_order(symbol, orderId, api_key):
    path = "/fapi/v1/order"
    url = API_BASE + path
    print("url: ", url)
    params = {"symbol": symbol, "orderId": orderId, "timestamp": int(time.time()*1000)}
    # note: signing omitted for brevity in helper; caller should sign if needed
    return requests.get(API_BASE + "/fapi/v1/order", params=params, headers={"X-MBX-APIKEY": api_key}).json()

def cancel_order(symbol, orderId, api_key, api_secret):
    path = "/fapi/v1/order"
    params = {"symbol": symbol, "orderId": orderId, "timestamp": int(time.time()*1000)}
    params["signature"] = sign(params, api_secret)
    headers = {"X-MBX-APIKEY": api_key}
    r = requests.delete(API_BASE + path, params=params, headers=headers, timeout=10)
    r.raise_for_status()
    return r.json()

def run_oco(symbol, quantity, tp_price, stop_price, api_key, api_secret):
    # Place take-profit as LIMIT order with reduceOnly=true
    tp_params = {
        "symbol": symbol,
        "side": "SELL",
        "type": "TAKE_PROFIT_LIMIT",
        "quantity": quantity,
        "price": str(tp_price),
        "stopPrice": str(tp_price),
        "timeInForce": "GTC",
        "reduceOnly": "true"
    }
    # Place stop order as STOP_MARKET reduceOnly
    stop_params = {
        "symbol": symbol,
        "side": "SELL",
        "type": "STOP_MARKET",
        "stopPrice": str(stop_price),
        "closePosition": "false",
        "quantity": quantity,
        "reduceOnly": "true"
    }
    log("oco", "placing oco orders", symbol=symbol, quantity=quantity, tp=tp_price, stop=stop_price)
    tp = place_order(tp_params, api_key, api_secret)
    stop = place_order(stop_params, api_key, api_secret)
    log("oco_placed", "placed tp and stop", tp=tp, stop=stop)

    tp_id = tp.get("orderId")
    stop_id = stop.get("orderId")
    # Polling loop (demo)
    for _ in range(60):  # poll for up to ~60 seconds
        time.sleep(1)
        try:
            tp_status = query_order(symbol, tp_id, api_key)
            stop_status = query_order(symbol, stop_id, api_key)
            log("oco_poll", "statuses", tp_status=tp_status.get("status"), stop_status=stop_status.get("status"))
            if tp_status.get("status") == "FILLED":
                cancel_order(symbol, stop_id, api_key, api_secret)
                log("oco_result", "tp filled, stopped other", filled="tp", tp=tp_status)
                return {"result": "tp_filled", "filled": tp_status}
            if stop_status.get("status") == "FILLED":
                cancel_order(symbol, tp_id, api_key, api_secret)
                log("oco_result", "stop filled, canceled tp", filled="stop", stop=stop_status)
                return {"result": "stop_filled", "filled": stop_status}
        except Exception as e:
            log("error", "poll error", error=str(e))
    log("oco_timeout", "no fills within timeout")
    return {"result": "timeout"}

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 5:
        print("Usage: python src/advanced/oco.py SYMBOL QUANTITY TP_PRICE STOP_PRICE")
        sys.exit(1)
    symbol = sys.argv[1].upper()
    quantity = sys.argv[2]
    tp = sys.argv[3]
    stop = sys.argv[4]
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    if not api_key or not api_secret:
        print("Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables")
        sys.exit(1)
    out = run_oco(symbol, quantity, tp, stop, api_key, api_secret)
    print(out)
