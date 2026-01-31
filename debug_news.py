import requests
import xml.etree.ElementTree as ET
from datetime import datetime
import pytz

feed_url = "http://nfs.faireconomy.media/ff_calendar_thisweek.xml"
print(f"Fetching {feed_url}...")

try:
    headers = {'User-Agent': 'Mozilla/5.0'}
    response = requests.get(feed_url, headers=headers, timeout=10)
    print(f"Status Code: {response.status_code}")
    
    root = ET.fromstring(response.content)
    events = []
    
    for item in root.findall('event'):
        title = item.find('title').text
        date_str = item.find('date').text
        time_str = item.find('time').text
        impact = item.find('impact').text
        
        print(f"[{date_str} {time_str}] {impact}: {title}")

except Exception as e:
    print(f"Error: {e}")
