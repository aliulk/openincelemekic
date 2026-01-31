
import MetaTrader5 as mt5
import time
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import config

def check_time():
    if not mt5.initialize(path=config.MT5_PATH):
        print("Init failed")
        return

    symbol = "BTCUSDm"
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        print(f"Tick is None for {symbol}")
    else:
        local_time = time.time()
        tick_time = tick.time
        diff = local_time - tick_time
        
        print(f"Symbol: {symbol}")
        print(f"Local Time (Epoch): {local_time}")
        print(f"Tick Time  (Epoch): {tick_time}")
        print(f"Difference (Secs): {diff}")
        print(f"Difference (Mins): {diff / 60:.2f}")

        import datetime
        print(f"Local Human: {datetime.datetime.fromtimestamp(local_time)}")
        print(f"Tick  Human: {datetime.datetime.fromtimestamp(tick_time)}")

    mt5.shutdown()

if __name__ == "__main__":
    check_time()
