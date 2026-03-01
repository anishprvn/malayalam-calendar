import json
import urllib.request
import urllib.error
import os

# Configuration
TARGET_YEAR = 2026

def fetch_json(url):
    try:
        with urllib.request.urlopen(url) as response:
            if response.status == 200:
                return json.loads(response.read().decode())
    except urllib.error.URLError as e:
        print(f"Failed to fetch {url}: {e}")
    return []

def fetch_holidays(year=TARGET_YEAR):
    holidays_map = {}

    # 1. Germany (DE) - Filter for Bavaria (DE-BY) which includes Munich
    url_de = f"https://date.nager.at/api/v3/publicholidays/{year}/DE"
    print(f"Fetching Germany holidays from {url_de}...")
    data_de = fetch_json(url_de)
    
    for h in data_de:
        counties = h.get('counties')
        # Keep if National (None) or Bavaria (DE-BY)
        if counties is None or 'DE-BY' in counties:
            d = h['date']
            if d not in holidays_map: holidays_map[d] = []
            
            holidays_map[d].append({
                "name": h.get('localName'),
                "flag": "DE",
                "desc": h.get('name')
            })

    # 2. India (IN) - Filter for Kerala (IN-KL)
    # Doesnt work as India is not in the API, but we keep the code for future use if needed
    # ToDo: Find an alternative source for India holidays if needed
    # ToDo: Help the API provider add India holidays in the future
    url_in = f"https://date.nager.at/api/v3/publicholidays/{year}/IN"
    print(f"Fetching India holidays from {url_in}...")
    data_in = fetch_json(url_in)

    for h in data_in:
        counties = h.get('counties')
        # Keep if National (None) or Kerala (IN-KL)
        if counties is None or 'IN-KL' in counties:
            d = h['date']
            if d not in holidays_map: holidays_map[d] = []
            
            # Check for duplicates/merges (e.g. Christmas)
            # We match based on the English name (h['name'])
            english_name = h.get('name')
            
            merged = False
            for existing in holidays_map[d]:
                # If the English description matches, we merge
                if existing['desc'] == english_name:
                    if "DE" in existing['flag'] and "IN" not in existing['flag']:
                        existing['flag'] = "DE-IN"
                        # Combine names: "Weihnachtstag / Christmas Day"
                        existing['name'] = f"{existing['name']} / {h.get('localName')}"
                    merged = True
                    break
            
            if not merged:
                holidays_map[d].append({
                    "name": h.get('localName'), # Usually English for IN
                    "flag": "IN",
                    "desc": h.get('name')
                })

    # Sort by date
    sorted_map = {k: holidays_map[k] for k in sorted(holidays_map)}
    
    # Setup paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    year_dir = os.path.join(base_dir, str(year))
    
    if not os.path.exists(year_dir):
        os.makedirs(year_dir)

    output_file = f"holidays_{year}.json"
    full_path = os.path.join(year_dir, output_file)
    
    with open(full_path, 'w', encoding='utf-8') as f:
        json.dump(sorted_map, f, indent=4, ensure_ascii=False)
    
    print(f"Successfully created {full_path}")

if __name__ == "__main__":
    fetch_holidays()