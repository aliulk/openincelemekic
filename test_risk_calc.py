
import sys
import os
import MetaTrader5 as mt5

# Add parent directory
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from modules.risk_manager import RiskManager
from modules.mt5_connector import MT5Connector
import config

def test_calc():
    print("--- Testing Risk Manager for ETHUSDm ---")
    connector = MT5Connector()
    if not connector.initialize():
        print("Failed to init connector")
        return

    rm = RiskManager(connector)
    
    # Check Account Info presence
    acc = connector.get_account_info()
    if not acc:
        print("Could not get account info, test might fail.")
    else:
        print(f"Balance: {acc.balance}")

    # Test 1: Normal case
    print("\nTest 1: Normal Calc (SL Delta = 50.0)")
    lot1 = rm.calculate_lot_size("ETHUSDm", 50.0)
    print(f"Result Lot: {lot1}")
    if lot1 < 0.1:
         print("FAIL: Lot size < 0.1 (Min Lot)")
    else:
         print("PASS: Lot size valid")

    # Test 2: Zero Delta (should return min lot 0.1)
    print("\nTest 2: Zero Delta (SL Delta = 0.0)")
    lot2 = rm.calculate_lot_size("ETHUSDm", 0.0)
    print(f"Result Lot: {lot2}")
    if lot2 != 0.1:
         print(f"FAIL: Expected 0.1, Got {lot2}")
    else:
         print("PASS: Returned Min Lot")

    connector.shutdown()

if __name__ == "__main__":
    test_calc()
