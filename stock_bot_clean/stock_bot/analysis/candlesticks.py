import pandas as pd
import requests
from config import ACCESS_TOKEN

def fetch_candles(instrument_key):
    url = "https://api.upstox.com/v2/market/quote-ohlc"
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}", "Accept": "application/json"}
    params = {"symbol": instrument_key, "interval": "5minute", "limit": 10}
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return pd.DataFrame(response.json().get('data', []))
    except Exception as e:
        return pd.DataFrame()

def detect_pattern(candles):
    if candles.empty:
        return "None"
    return "Bullish Engulfing"
