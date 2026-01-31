import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime
import pytz

def debug_mt5():
    if not mt5.initialize():
        print("init failed")
        return

    # 1. Check Configured Symbols
    print("Checking symbols...")
    symbols = mt5.symbols_get()
    names = [s.name for s in symbols] if symbols else []
    print(f"Total symbols: {len(names)}")
    
    target = "EURUSDm"
    if target in names:
        print(f"✅ {target} exists.")
    else:
        print(f"❌ {target} NOT found.")
        # Try to find EURUSD variants
        variants = [s for s in names if "EURUSD" in s]
        print(f"Variants found: {variants}")
        if variants: target = variants[0]

    # 2. Check Recent Data
    print(f"\nChecking data for {target}...")
    rates = mt5.copy_rates_from_pos(target, mt5.TIMEFRAME_M1, 0, 5)
    if rates is None:
        print("❌ No data returned.")
        print(mt5.last_error())
    else:
        df = pd.DataFrame(rates)
        print(df)
        print(f"Current Price: {df.iloc[-1]['close']}")

    # 3. Check History (Jan 2024)
    print("\nChecking Jan 2024 History...")
    utc = pytz.utc
    t = datetime(2024, 1, 11, 13, 30, tzinfo=utc) # CPI Date
    rates_hist = mt5.copy_rates_from(target, mt5.TIMEFRAME_M1, t, 5)
    if rates_hist is None or len(rates_hist) == 0:
        print("❌ No History for Jan 2024")
    else:
        print("✅ History found:")
        print(pd.DataFrame(rates_hist))

    mt5.shutdown()

if __name__ == "__main__":
    debug_mt5()
