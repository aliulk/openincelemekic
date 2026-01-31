
import MetaTrader5 as mt5
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import config

def debug_account():
    print("--- Debugging MT5 Account Info ---")
    if not mt5.initialize(path=config.MT5_PATH):
        print(f"initialize() failed, error code = {mt5.last_error()}")
        return

    # Check connection state
    terminal_info = mt5.terminal_info()
    if terminal_info:
        print(f"Terminal Connected: {terminal_info.connected}")
        print(f"Trade Allowed: {terminal_info.trade_allowed}")
    else:
        print("Failed to get terminal info")

    # Try account info
    account_info = mt5.account_info()
    if account_info is None:
        error_code = mt5.last_error()
        print(f"\n❌ FAIL: mt5.account_info() returned None.")
        print(f"Error Code: {error_code}")
        print(f"Error Description: {mt5.last_error()}")
        
        # Interpret common codes
        if error_code[0] == 1:
            print("Hint: Generic Success? (Weird if None)")
        elif error_code[0] == -1:
             print("Hint: Generic Fail.")
        elif error_code[0] == 10004:
             print("Hint: Requote")
        elif error_code[0] == 10018:
             print("Hint: Market Closed?")
    else:
        print(f"\n✅ SUCCESS: Account Info Retrieved")
        print(f"Login: {account_info.login}")
        print(f"Leverage: {account_info.leverage}")
        print(f"Balance: {account_info.balance}")
        print(f"Equity: {account_info.equity}")
        
    mt5.shutdown()

if __name__ == "__main__":
    debug_account()
