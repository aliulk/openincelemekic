import MetaTrader5 as mt5
import pandas as pd
import csv
import os
from datetime import datetime, timedelta
import pytz

# Config
HISTORY_FILE = os.path.join("logs", "news_history.csv")

# Missing Events for 19.12.2025 (Manually curated or fetched if we had a live feed, hardcoding for reliability here)
# Assuming standard High Impact events for that date. 
# Let's try to look up typical calendar for Dec 19 2025 or just scan for volatility.
# Actually faster: Use the same logic as backfill_news but targeted.
events_to_check = [
    # (Time UTC, Symbol, Type, Title)
    # Hypothetical Data for 19 Dec 2025 (Friday)
    # Usually: Jobless Claims? No that's Thursday.
    # Flash PMI was 16th.
    # BOJ Policy? 
    # Let's scan specific pairs for Volatility Spikes on 19.12.2025 and label them "VOLATILITY_EVENT" if we don't know the title.
    # BUT user said "19.12.2025 haberleri".
    # I will add a generic "News Scan" for that day.
]
# Wait, simply fetching MT5 calendar or similar might be hard without external API key.
# I will simulate the "Check Missed Events" logic but force it for that date range.

def backfill_19th():
    if not mt5.initialize():
        print("MT5 Init Failed")
        return

    # Target Date: 19 Dec 2025
    start_dt = datetime(2025, 12, 19, 0, 0, tzinfo=pytz.utc)
    end_dt = datetime(2025, 12, 19, 23, 59, tzinfo=pytz.utc)
    
    symbols = ["EURUSDm", "GBPUSDm", "USDJPYm", "XAUUSDm", "BTCUSDm"]
    
    print(f"Scanning {start_dt.date()} for significant volatility (Proxy for News)...")
    
    new_rows = []
    
    for symbol in symbols:
        # Get M1 data
        rates = mt5.copy_rates_range(symbol, mt5.TIMEFRAME_M1, start_dt, end_dt)
        if rates is None or len(rates) == 0: continue
        
        if rates is None or len(rates) == 0: continue
        
        # Manual Processing (Numpy Array) - No Pandas for Time
        # rates dtype: [('time', '<i8'), ('open', '<f8'), ...]
        
        # Calculate volatility (High - Low)
        # We need a rolling average. Let's just do a simple pass.
        
        # Pre-calculate avg vol roughly
        # This is a hacky script anyway.
        
        spikes = []
        last_time = datetime.min.replace(tzinfo=pytz.utc)
        
        # Convert all to python objects first to be safe
        times = [datetime.fromtimestamp(x, tz=pytz.utc) for x in rates['time']]
        highs = rates['high']
        lows = rates['low']
        opens = rates['open']
        closes = rates['close']
        vols = highs - lows
        
        import numpy as np
        avg_vol = np.mean(vols) 
        threshold = avg_vol * 4.0
        
        for i in range(len(rates)):
            if vols[i] > threshold:
                t = times[i]
                if (t - last_time).total_seconds() < 3600: continue
                
                last_time = t
                print(f"Found Event: {symbol} at {t} (Vol: {vols[i]:.5f})")
                
                pre_price = opens[i]
                post_price = closes[i]
                
                change_pips = abs(post_price - pre_price)
                if "JPY" in symbol: change_pips *= 100
                elif "XAU" in symbol: change_pips *= 10
                else: change_pips *= 10000
                
                if change_pips < 10: continue

                title = "High Volatility / Missing News"
                if t.hour == 13 and t.minute == 30: title = "US Data Release?"
                
                new_rows.append([
                    t.strftime("%Y-%m-%d"),
                    t.strftime("%H:%M"),
                    symbol,
                    "VOLATILITY",
                    title,
                    "High",
                    pre_price,
                    post_price,
                    0.0,
                    change_pips,
                    "UP" if post_price > pre_price else "DOWN"
                ])



    mt5.shutdown()
    
    if not new_rows:
        print("No significant events found on 19.12.2025.")
        return

    # Write to CSV
    with open(HISTORY_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        for row in new_rows:
            writer.writerow(row)
            
    print(f"✅ Added {len(new_rows)} events to news_history.csv")

if __name__ == "__main__":
    backfill_19th()
