# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (真實聯網行情中繼站)
模組: live_market_fetcher.py
功能: 
  - 連網時: 即時拉取真實市場實時價格:
    1. 外匯匯差 (美金 / 歐元 / 台幣): USD/TWD, EUR/TWD, EUR/USD
    2. 股票標的: NVDA, TSLA, AAPL, 0050.TW
    3. 加密貨幣: Binance 24/7 BTC, ETH
  - 斷網/離線時: 自動秒切本機離線仿真引擎，永不炸裂 (Dual-Mode 雙模架構)
"""

import urllib.request
import json
import time

def fetch_real_or_simulated_price(symbol: str = "USDTWD=X") -> dict:
    """拉取即時真實網路行情，有網抓真價，無網平滑接管"""
    symbol_upper = symbol.upper().strip()
    t0 = time.perf_counter()
    
    # 符號名稱正規化
    sym_map = {
        "USD/TWD": "USDTWD=X",
        "USDTWD": "USDTWD=X",
        "EUR/TWD": "EURTWD=X",
        "EURTWD": "EURTWD=X",
        "EUR/USD": "EURUSD=X",
        "EURUSD": "EURUSD=X",
        "0050": "0050.TW",
        "2330": "2330.TW"
    }
    query_sym = sym_map.get(symbol_upper, symbol_upper)

    # 1. 支援 Yahoo Finance (外匯 + 美股 + 台股)
    yahoo_indicators = ["USDTWD=X", "EURTWD=X", "EURUSD=X", "NVDA", "TSLA", "AAPL", "SPY", "QQQ", "GLD", "0050.TW", "2330.TW"]
    if any(query_sym == ind or query_sym.startswith(ind) for ind in yahoo_indicators):
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{query_sym}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=2.5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                meta = data["chart"]["result"][0]["meta"]
                cur_price = float(meta["regularMarketPrice"])
                prev_close = float(meta.get("chartPreviousClose", cur_price))
                change_pct = round(((cur_price - prev_close) / prev_close) * 100, 3)
                elapsed = round((time.perf_counter() - t0) * 1000, 2)
                return {
                    "symbol": query_sym,
                    "price": cur_price,
                    "prev_close": prev_close,
                    "change_pct": f"{'+' if change_pct >= 0 else ''}{change_pct}%",
                    "source": "REAL_INTERNET_LIVE (Yahoo Finance)",
                    "latency_ms": elapsed,
                    "is_live": True
                }
        except Exception:
            pass

    # 2. 支援 Binance API (24/7 全天候實時波動)
    if "BTC" in symbol_upper or "ETH" in symbol_upper or "SOL" in symbol_upper:
        pair = "BTCUSDT" if "BTC" in symbol_upper else ("ETHUSDT" if "ETH" in symbol_upper else "SOLUSDT")
        url = f"https://api.binance.com/api/v3/ticker/price?symbol={pair}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=2.0) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                price = float(data["price"])
                elapsed = round((time.perf_counter() - t0) * 1000, 2)
                return {
                    "symbol": pair,
                    "price": price,
                    "prev_close": price,
                    "change_pct": "+0.0%",
                    "source": "REAL_INTERNET_LIVE (Binance API 24/7)",
                    "latency_ms": elapsed,
                    "is_live": True
                }
        except Exception:
            pass

    # 3. 斷網/離線備援接管
    elapsed = round((time.perf_counter() - t0) * 1000, 2)
    base_defaults = {
        "USDTWD=X": 31.91,
        "EURTWD=X": 35.743,
        "EURUSD=X": 1.1206,
        "NVDA": 229.28,
        "TSLA": 382.70,
        "AAPL": 336.64,
        "0050.TW": 114.95
    }
    base_price = base_defaults.get(query_sym, 31.91)
    return {
        "symbol": query_sym,
        "price": base_price,
        "prev_close": base_price,
        "change_pct": "+0.0%",
        "source": "OFFLINE_LOCAL_ENGINE (斷網平滑接管)",
        "latency_ms": elapsed,
        "is_live": False
    }

if __name__ == "__main__":
    for s in ["USD/TWD", "EUR/TWD", "EUR/USD"]:
        res = fetch_real_or_simulated_price(s)
        print(f"實時匯率 {s}: {res['price']} ({res['source']}) 耗時 {res['latency_ms']}ms")
