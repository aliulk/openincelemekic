
import MetaTrader5 as mt5
import sys
import os

# Add parent directory to path to import config if needed, though we primarily need MT5 here
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import config

def debug_symbol(symbol):
    if not mt5.initialize(path=config.MT5_PATH):
        print(f"initialize() failed, error code = {mt5.last_error()}")
        return

    print(f"--- Debugging Symbol: {symbol} ---")
    info = mt5.symbol_info(symbol)
    if info is None:
        print(f"{symbol} not found or not visible!")
    else:
        print(f"  volume_min: {info.volume_min}")
        print(f"  volume_max: {info.volume_max}")
        print(f"  volume_step: {info.volume_step}")
        print(f"  trade_contract_size: {info.trade_contract_size}")
        print(f"  trade_tick_value: {info.trade_tick_value}")
        print(f"  trade_tick_size: {info.trade_tick_size}")
        print(f"  digits: {info.digits}")
        print(f"  currency_profit: {info.currency_profit}")
    
    mt5.shutdown()

if __name__ == "__main__":
    debug_symbol("ETHUSDm")
