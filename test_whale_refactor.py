
from modules.whale_manager import WhaleManager
import pandas as pd

def test_whale_manager():
    wm = WhaleManager()
    
    # Mock Data (Not really used anymore for trend, but required by signature)
    df = pd.DataFrame({'close': [100, 101, 102]}) 
    
    # 1. Test UPTREND + BUY (Should Buy)
    smc_data = {
        'has_whale': True,
        'whale_detected': True, # Ensuring compatibility with both keys just in case
        'whale_type': 'BUY',
        'structure': 'UPTREND'
    }
    
    res = wm.evaluate_whale_event("BTCUSD", smc_data, df, ai_context={'confidence': 0.8})
    print(f"Test 1 (Up+Buy): Action={res['action']}, Reason={res['reason']}")
    
    # 2. Test NEUTRAL Structure (Should Skip)
    smc_data['structure'] = 'NEUTRAL'
    # smc_data['whale_detected'] is implicitly True
    
    res = wm.evaluate_whale_event("BTCUSD", smc_data, df, ai_context={'confidence': 0.5})
    print(f"Test 2 (Neutral): Action={res['action']}, Reason={res['reason']}")

    # 3. Test Old 'RSI' influence check (Ensure it doesn't crash or use RSI)
    # We pass an empty DF or one without RSI column to prove it doesn't need it.
    
if __name__ == "__main__":
    test_whale_manager()
