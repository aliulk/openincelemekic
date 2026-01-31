import requests
import xml.etree.ElementTree as ET
from datetime import datetime

url = "http://nfs.faireconomy.media/ff_calendar_thisweek.xml"

try:
    print(f"Fetching {url}...")
    headers = {'User-Agent': 'Mozilla/5.0'}
    response = requests.get(url, headers=headers, timeout=10)
    
    if response.status_code == 200:
        print("Success! Size:", len(response.content))
        root = ET.fromstring(response.content)
        
        # Parse first 5 items
        count = 0
        for event in root.findall('event'):
            title = event.find('title').text
            country = event.find('country').text
            date = event.find('date').text
            time = event.find('time').text
            impact = event.find('impact').text
            
            print(f"Event: {title} | {country} | {date} {time} | Impact: {impact}")
            count += 1
            if count >= 5: break
            
        if count == 0:
            print("XML parsed but no events found (Maybe empty for weekend?).")
    else:
        print(f"Failed. Status: {response.status_code}")
except Exception as e:
    print(f"Error: {e}")
