import MetaTrader5 as mt5
import pandas as pd
import os
from datetime import datetime, timedelta
import pytz

# Config
SYMBOL = "BTCUSDm"
TIMEFRAME = mt5.TIMEFRAME_M1
DAYS_BACK = 14
OUTPUT_FILE = "logs/stress_test_data.csv"

def fetch_data():
    if not mt5.initialize():
        print("MT5 init failed")
        return False

    # Calculate time range
    now = datetime.now()
    start = now - timedelta(days=DAYS_BACK)
    
    print(f"Fetching {SYMBOL} data from {start} to {now}...")
    
    # Fetch M1 Data (High Resolution)
    rates = mt5.copy_rates_range(SYMBOL, TIMEFRAME, start, now)
    
    if rates is None or len(rates) == 0:
        print(f"No data for {SYMBOL}")
        return False

    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    
    # Backtrader CSV Format:
    # datetime,open,high,low,close,volume,openinterest
    df.rename(columns={'tick_volume': 'volume'}, inplace=True)
    df['openinterest'] = 0
    
    # Save to CSV
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"Data saved to {OUTPUT_FILE} ({len(df)} rows)")
    
    mt5.shutdown()
    return True

if __name__ == "__main__":
    fetch_data()
