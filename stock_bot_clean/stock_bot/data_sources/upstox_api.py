import pandas as pd
import requests
import os
from datetime import datetime
from config import ACCESS_TOKEN
from alerts.telegram_bot import send_error_alert

CACHE_FILE = "instruments_cache.csv"

def get_master_instruments(symbol):
    url = "https://api.upstox.com/v2/instruments/nse"
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}", "Accept": "application/json"}
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        df = pd.DataFrame(response.json().get('data', []))
        df.to_csv(CACHE_FILE, index=False)
        return df
    except Exception as e:
        send_error_alert(symbol, f"Failed to fetch instruments: {e}")
        return None

def find_instrument_key(symbol):
    df = get_master_instruments(symbol)
    if df is None:
        return None
    filter_df = df[df['tradingsymbol'] == symbol]
    return filter_df['instrument_key'].iloc[0] if not filter_df.empty else None

def get_nearest_expiry_options(instrument_key):
    url = f"https://api.upstox.com/v2/option/contracts"
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}", "Accept": "application/json"}
    try:
        response = requests.get(url, headers=headers, params={"instrument_key": instrument_key})
        response.raise_for_status()
        contracts = response.json().get('data', [])
        expiries = sorted([c['expiry'] for c in contracts])
        nearest_expiry = expiries[0] if expiries else None
        option_keys = [c['instrument_key'] for c in contracts if c['expiry'] == nearest_expiry]
        return nearest_expiry, option_keys
    except Exception as e:
        send_error_alert(instrument_key, f"Failed to fetch option contracts: {e}")
        return None, None

def fetch_option_chain(instrument_key, expiry_date):
    url = f"https://api.upstox.com/v2/option/chain"
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}", "Accept": "application/json"}
    params = {"instrument_key": instrument_key, "expiry_date": expiry_date}
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        df = pd.DataFrame(response.json().get('data', []))
        return df[['strike_price', 'oi', 'ltp', 'delta', 'theta', 'volume', 'option_type']]
    except Exception as e:
        send_error_alert(instrument_key, f"Failed to fetch option chain: {e}")
        return None
