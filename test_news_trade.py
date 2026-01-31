
import os
import sys
from datetime import datetime, timedelta
import pytz

# Add parent dir to path
sys.path.append(os.getcwd())

from modules.news_manager import NewsManager

# Mock NewsManager to avoid real HTTP requests
class MockNewsManager(NewsManager):
    def __init__(self):
        super().__init__()
        self.news_cache = []
        self.active_events = {}

    def inject_event(self, symbol, impact="High", minutes_ago=0):
        now = datetime.now(pytz.utc)
        event_time = now - timedelta(minutes=minutes_ago)
        
        self.news_cache.append({
            'title': "TEST EVENT",
            'currency': "USD", # Assuming symbol is USD pair
            'impact': impact,
            'time': event_time
        })
        print(f"💉 Injected {impact} Event at {event_time}")

def test_news_breakout():
    nm = MockNewsManager()
    symbol = "EURUSDm"
    
    # 1. Inject Event happening NOW
    nm.inject_event(symbol, "High", minutes_ago=1)
    
    # 2. First Pass: Record Pre-Price
    price_1 = 1.1000
    print(f"--- Pass 1: Price {price_1} ---")
    res1 = nm.evaluate_news_signal(symbol, price_1)
    print(f"Result 1: {res1}")
    
    if res1 is None and len(nm.active_events) > 0:
        print("✅ Correctly started monitoring.")
    else:
        print("❌ Failed to start monitoring.")
        
    # 3. Second Pass: Small Move (No Trigger)
    price_2 = 1.1010 # +10 pips
    print(f"--- Pass 2: Price {price_2} (+10 pips) ---")
    res2 = nm.evaluate_news_signal(symbol, price_2)
    print(f"Result 2: {res2}")
    
    if res2 is None:
        print("✅ Correctly ignored small move.")
    else:
        print(f"❌ Triggered too early: {res2}")

    # 4. Third Pass: Big Move (Trigger Buy)
    price_3 = 1.1025 # +25 pips (Threshold is 20)
    print(f"--- Pass 3: Price {price_3} (+25 pips) ---")
    res3 = nm.evaluate_news_signal(symbol, price_3)
    print(f"Result 3: {res3}")
    
    if res3 and res3['action'] == 'BUY':
        print("✅ SUCCESS: Triggered BUY Signal!")
    else:
        print(f"❌ Failed to trigger. Result: {res3}")

if __name__ == "__main__":
    test_news_breakout()
