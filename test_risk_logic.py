
import sys
import os
import unittest
from unittest.mock import MagicMock

# Add parent directory
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from modules.risk_manager import RiskManager
import config

class MockAccountInfo:
    def __init__(self, balance):
        self.balance = balance

class MockSymbolInfo:
    def __init__(self, min_vol, max_vol, step, contract_size, tick_val, tick_size):
        self.volume_min = min_vol
        self.volume_max = max_vol
        self.volume_step = step
        self.trade_contract_size = contract_size
        self.trade_tick_value = tick_val
        self.trade_tick_size = tick_size

class TestRiskManager(unittest.TestCase):
    def setUp(self):
        self.mock_connector = MagicMock()
        self.rm = RiskManager(self.mock_connector)
        
        # Setup mock return values
        self.mock_connector.get_account_info.return_value = MockAccountInfo(10000.0)
        
        # Mock mt5.symbol_info call inside risk_manager
        # We need to mock mt5 module or the connector if the risk manager called connector for symbol info.
        # But `risk_manager.py` calls `mt5.symbol_info(symbol)` directly on line 28.
        # So we need to mock mt5.
        pass

    def test_eth_calculation(self):
        # We need to patch mt5 inside risk_manager module
        import modules.risk_manager as rm_module
        original_mt5 = rm_module.mt5
        
        try:
            mock_mt5 = MagicMock()
            rm_module.mt5 = mock_mt5
            
            # Setup ETHUSDm info: Min 0.1, Step 0.01
            eth_info = MockSymbolInfo(0.1, 2000.0, 0.01, 1.0, 0.01, 0.01)
            mock_mt5.symbol_info.return_value = eth_info
            
            # Test 1: Zero Delta -> Should return 0.1 (Min Lot) NOT 0.01
            lot = self.rm.calculate_lot_size("ETHUSDm", 0.0)
            print(f"Test Zero Delta: {lot}")
            self.assertEqual(lot, 0.1, "Should return min_lot 0.1 for zero delta")
            
            # Test 2: Huge Delta (Tiny calculated lot) -> Should clamp to 0.1
            # Risk = 1% of 10000 = 100
            # Lot = 100 / (1.0 * 10000) = 0.01
            # Min lot is 0.1 -> Should clamp to 0.1
            lot2 = self.rm.calculate_lot_size("ETHUSDm", 10000.0)
            print(f"Test Clamp Min: {lot2}")
            self.assertEqual(lot2, 0.1, "Should clamp to min_lot 0.1")
            
            # Test 3: Normal
            # Formula: Lot = Risk / (steps * tick_val)
            # Risk = 100
            # SL Delta = 50.0. Tick Size = 0.01. Steps = 5000.
            # Denom = 5000 * 0.01 = 50.
            # Lot = 100 / 50 = 2.0.
            lot3 = self.rm.calculate_lot_size("ETHUSDm", 50.0)
            print(f"Test Normal: {lot3}")
            self.assertEqual(lot3, 2.0, "Should return correct calculation")

        finally:
            rm_module.mt5 = original_mt5

if __name__ == '__main__':
    unittest.main()
