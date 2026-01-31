import sys
import os
import pandas as pd
from datetime import datetime, timedelta
import pytz

# Mock Config
sys.path.append(os.getcwd())
import config

from modules.news_manager import NewsManager

# Setup Manager
nm = NewsManager()

# Mock Cache to Simulate "Upcoming Event"
print("Setting up Mock Event...")
now_utc = datetime.now(pytz.utc)
event_time = now_utc + timedelta(minutes=15) # 15 mins from now

mock_event = {
    'title': 'Initial Jobless Claims', # Matches our Backfill
    'type': 'LABOR',
    'currency': 'USD',
    'time': event_time,
    'impact': 'High',
    'sentiment': -0.1
}

nm.news_cache = [mock_event]
print(f"Mock Event: {mock_event['title']} at {mock_event['time']}")

# Force Reload of Data System to see our backfilled data
nm.data_system.sync_data()

# Check Impact
print("\nChecking Impact for XAUUSDm...")
is_danger, msg, bias, signal = nm.check_news_impact("XAUUSDm")

print(f"\n--- RESULT ---")
print(f"Is Danger: {is_danger}")
print(f"Message: {msg}")
print(f"Bias: {bias}")
print(f"Trade Signal: {signal}")

if signal:
    print(f"✅ SUCCESS: Predictive Logic Triggered! Signal: {signal}")
else:
    print(f"❌ FAIL: No Signal. Bias may be weak or history insufficient.")
