import requests
import xml.etree.ElementTree as ET
from datetime import datetime

url = "http://nfs.faireconomy.media/ff_calendar_thisweek.xml"
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}

print(f"Fetching {url}...")
try:
    response = requests.get(url, headers=headers, timeout=10)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        root = ET.fromstring(response.content)
        count = 0
        print("\n--- Events Found ---")
        for item in root.findall('event'):
            title = item.find('title').text
            country = item.find('country').text
            date = item.find('date').text
            time = item.find('time').text
            impact = item.find('impact').text
            
            # Print first 5 events regardless of impact to prove connection
            if count < 5:
                print(f"[{impact}] {country} - {title} ({date} {time})")
            
            if impact == 'High':
                print(f"--> HIGH IMPACT: {country} - {title}")
                
            count += 1
            
        print(f"\nTotal Events: {count}")
    else:
        print("Failed to fetch content.")
except Exception as e:
    print(f"Error: {e}")
