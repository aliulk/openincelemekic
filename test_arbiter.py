
import unittest
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from modules.arbiter import SignalArbiter

class TestArbiter(unittest.TestCase):
    def setUp(self):
        self.arbiter = SignalArbiter()
        
    def test_no_conflict(self):
        proposals = [
            {'symbol': 'BTCUSDm', 'signal': 1, 'confidence': 0.8},
            {'symbol': 'ETHUSDm', 'signal': 1, 'confidence': 0.75}
        ]
        result = self.arbiter.resolve_conflicts(proposals)
        self.assertEqual(len(result), 2)
        
    def test_conflict_resolution_ambiguous(self):
        # BTC Buy, ETH Sell -> Similar confidence -> Block Both
        proposals = [
            {'symbol': 'BTCUSDm', 'signal': 1, 'confidence': 0.60},
            {'symbol': 'ETHUSDm', 'signal': -1, 'confidence': 0.62}
        ]
        result = self.arbiter.resolve_conflicts(proposals)
        self.assertEqual(len(result), 0, "Should block both due to ambiguous conflict")
        
    def test_conflict_resolution_winner(self):
        # BTC Buy (Strong), ETH Sell (Weak) -> Keep BTC
        proposals = [
            {'symbol': 'BTCUSDm', 'signal': 1, 'confidence': 0.90},
            {'symbol': 'ETHUSDm', 'signal': -1, 'confidence': 0.60}
        ]
        result = self.arbiter.resolve_conflicts(proposals)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['symbol'], 'BTCUSDm', "BTC should win")

if __name__ == '__main__':
    unittest.main()
