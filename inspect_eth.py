import MetaTrader5 as mt5
import pandas as pd
import sys
import os

# Init
mt5.initialize()

symbol = "ETHUSDm"
info = mt5.symbol_info(symbol)

if info:
    print(f"SYMBOL: {symbol}")
    print(f"  Contract Size: {info.trade_contract_size}")
    print(f"  Tick Value: {info.trade_tick_value}")
    print(f"  Tick Size: {info.trade_tick_size}")
    print(f"  Min Lot: {info.volume_min}")
    print(f"  Step: {info.volume_step}")
    
    # Simulation
    risk = 100.0
    entry = 3000.0
    sl = 2950.0 # 50$ delta
    delta = entry - sl
    
    print(f"\nSCENARIO: Risk=${risk}, Delta=${delta}")
    
    # Formula 1 (Current)
    lot1 = risk / (info.trade_contract_size * delta)
    print(f"  Method 1 (Risk/Contract*Delta): {lot1} -> Rounded: {round(lot1, 2)}")
    
    # Formula 2 (Tick Value)
    # Profit = (Delta / TickSize) * TickValue * Volume
    # Risk = (Delta / TickSize) * TickValue * Volume
    # Volume = Risk / ((Delta / TickSize) * TickValue)
    if info.trade_tick_size > 0 and info.trade_tick_value > 0:
        steps = delta / info.trade_tick_size
        lot2 = risk / (steps * info.trade_tick_value)
        print(f"  Method 2 (Tick Value): {lot2} -> Rounded: {round(lot2, 2)}")
    else:
        print("  Method 2 Failed (Tick size/value 0)")

else:
    print("Symbol not found")

mt5.shutdown()
