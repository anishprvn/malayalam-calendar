import json
from datetime import date, timedelta, datetime, timezone
import math
import os
import urllib.request

# Configuration
TARGET_YEAR = 2026

def generate_calendar():
    # Setup paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    year_dir = os.path.join(base_dir, str(TARGET_YEAR))

    # Load accurate data from malayalam-{year}.json
    with open(os.path.join(year_dir, f'malayalam-{TARGET_YEAR}.json'), 'r', encoding='utf-8') as f:
        source_data = json.load(f)
    
    # Create a lookup map: "MONTH-DAY" -> Day Data
    day_lookup = {}
    for m in source_data["months"]:
        m_name = m["name"] # "January"
        for d in m["days"]:
            key = f"{m_name.upper()}-{d['date']}"
            day_lookup[key] = d

    year = TARGET_YEAR
    start_date = date(year, 1, 1)
    end_date = date(year, 12, 31)
    
    # --- Moon Phase Data (NASA) ---
    moon_file = os.path.join(year_dir, f'mooninfo_{TARGET_YEAR}.json')
    if not os.path.exists(moon_file):
        print("Downloading moon phase data from NASA...")
        url = f"https://svs.gsfc.nasa.gov/vis/a000000/a005500/a005587/mooninfo_{TARGET_YEAR}.json"
        urllib.request.urlretrieve(url, moon_file)
    
    with open(moon_file, 'r', encoding='utf-8') as f:
        moon_data = json.load(f)

    # Process Moon Data to find events in IST (UTC+5:30)
    # We will map "YYYY-MM-DD" -> "full" | "new" | "waxing" | "waning"
    moon_phase_map = {}
    ist_offset = timedelta(hours=5, minutes=30)
    
    # Identify Full and New moons based on phase peaks/troughs
    # NASA JSON structure usually has 'time', 'phase' (illumination), 'age'
    # We'll iterate and find local maxima (Full) and minima (New)
    
    for i in range(1, len(moon_data) - 1):
        prev_p = moon_data[i-1]['phase']
        curr_p = moon_data[i]['phase']
        next_p = moon_data[i+1]['phase']
        
        event_type = None
        if curr_p >= prev_p and curr_p > next_p and curr_p > 98.0:
            event_type = "full"
        elif curr_p <= prev_p and curr_p < next_p and curr_p < 2.0:
            event_type = "new"
        elif prev_p < 50.0 and curr_p >= 50.0:
            event_type = "first_quarter"
        elif prev_p > 50.0 and curr_p <= 50.0:
            event_type = "last_quarter"
            
        if event_type:
            # Convert UTC string to datetime object
            # Format ex: "01 Jan 2026 00:00 UT"
            utc_dt = datetime.strptime(moon_data[i]['time'], '%d %b %Y %H:%M UT')
            ist_dt = utc_dt + ist_offset
            date_key = ist_dt.date().isoformat()
            moon_phase_map[date_key] = {"type": event_type, "illumination": curr_p}

    # Fill in waxing/waning for days without events
    # We can use the 'age' field from the noon record of each day
    # Age 0-14.8 ~ Waxing, 14.8-29.5 ~ Waning
    for entry in moon_data:
        utc_dt = datetime.strptime(entry['time'], '%d %b %Y %H:%M UT')
        ist_dt = utc_dt + ist_offset
        
        # We pick a sample time near noon IST to determine the general phase for the day
        if ist_dt.hour == 12: 
            date_key = ist_dt.date().isoformat()
            if date_key not in moon_phase_map:
                m_type = "waning" if entry['age'] > 14.76 else "waxing"
                moon_phase_map[date_key] = {"type": m_type, "illumination": entry['phase']}

    # Holidays
    holidays = {}
    holidays_path = os.path.join(year_dir, f'holidays_{TARGET_YEAR}.json')
    
    if os.path.exists(holidays_path):
        with open(holidays_path, 'r', encoding='utf-8') as f:
            raw_holidays = json.load(f)
            for d_str, h_list in raw_holidays.items():
                holidays[date.fromisoformat(d_str)] = h_list
    else:
        print(f"Warning: {holidays_path} not found.")

    # --- Images ---
    img_dir = os.path.join(base_dir, 'img')
    images = []
    if os.path.exists(img_dir):
        images = sorted([f for f in os.listdir(img_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))])

    # --- Generation Loop ---
    
    months_data = []
    current_month_data = None
    
    delta = timedelta(days=1)
    curr = start_date

    while curr <= end_date:
        month_name = curr.strftime("%B").upper()
        
        # Start new month object if needed
        if current_month_data is None or current_month_data["month"] != month_name:
            if current_month_data:
                months_data.append(current_month_data)
            
            py_wd = curr.weekday()
            css_start_day = (py_wd + 1) % 7
            
            current_month_data = {
                "year": year,
                "month": month_name,
                "malMonthHeader": "", # Will populate later
                "startDayOfWeek": css_start_day,
                "days": [],
                "_mal_months_seen": [] # Temp storage
            }

            if images:
                img_idx = (curr.month - 1) % len(images)
                current_month_data["backgroundImage"] = f"img/{images[img_idx]}"

        # Get data from lookup
        lookup_key = f"{month_name}-{curr.day}"
        day_info = day_lookup.get(lookup_key, {})
        
        # Malayalam Data
        mal_month = day_info.get("malayalamMonth", "")
        mal_day = day_info.get("malayalamDay", "")
        star = day_info.get("naksatra", "")
        
        # Track seen mal months for header
        if mal_month and mal_month not in current_month_data["_mal_months_seen"]:
            current_month_data["_mal_months_seen"].append(mal_month)

        # Moon Phase from NASA Data
        date_str = curr.isoformat()
        moon_info = moon_phase_map.get(date_str, {"type": "waxing", "illumination": 50.0})

        # Day Object
        day_obj = {
            "date": curr.day,
            "malDate": str(mal_day),
            "star": star,
            "moon": moon_info["type"],
            "moon_illumination": moon_info["illumination"],
            "isSunday": curr.weekday() == 6
        }

        # Add Malayalam Month Name if it's the 1st
        if mal_day == 1 or curr.day == 1:
            day_obj["malMonth"] = mal_month

        # Add Holidays
        if curr in holidays:
            day_obj["holidays"] = holidays[curr]
            day_obj["isHoliday"] = True

        current_month_data["days"].append(day_obj)
        curr += delta

    # Append last month
    if current_month_data:
        months_data.append(current_month_data)

    # Post-process headers
    for m in months_data:
        seen = m.pop("_mal_months_seen")
        m["malMonthHeader"] = " - ".join(seen)

    # Output JSON
    output_file = os.path.join(year_dir, f'calendar-data-{TARGET_YEAR}.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({"year": TARGET_YEAR, "months": months_data}, f, ensure_ascii=False, indent=4)

if __name__ == "__main__":
    generate_calendar()
    print(f"Calendar data generated: calendar-data-{TARGET_YEAR}.json")
import json
from datetime import date, timedelta, datetime, timezone
import math
import os
import urllib.request

# Configuration
TARGET_YEAR = 2026

def generate_calendar():
    # Setup paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    year_dir = os.path.join(base_dir, str(TARGET_YEAR))

    # Load accurate data from malayalam-{year}.json
    with open(os.path.join(year_dir, f'malayalam-{TARGET_YEAR}.json'), 'r', encoding='utf-8') as f:
        source_data = json.load(f)
    
    # Create a lookup map: "MONTH-DAY" -> Day Data
    day_lookup = {}
    for m in source_data["months"]:
        m_name = m["name"] # "January"
        for d in m["days"]:
            key = f"{m_name.upper()}-{d['date']}"
            day_lookup[key] = d

    year = TARGET_YEAR
    start_date = date(year, 1, 1)
    end_date = date(year, 12, 31)
    
    # --- Moon Phase Data (NASA) ---
    moon_file = os.path.join(year_dir, f'mooninfo_{TARGET_YEAR}.json')
    if not os.path.exists(moon_file):
        print("Downloading moon phase data from NASA...")
        url = f"https://svs.gsfc.nasa.gov/vis/a000000/a005500/a005587/mooninfo_{TARGET_YEAR}.json"
        urllib.request.urlretrieve(url, moon_file)
    
    with open(moon_file, 'r', encoding='utf-8') as f:
        moon_data = json.load(f)

    # Process Moon Data to find events in IST (UTC+5:30)
    # We will map "YYYY-MM-DD" -> "full" | "new" | "waxing" | "waning"
    moon_phase_map = {}
    ist_offset = timedelta(hours=5, minutes=30)
    
    # Identify Full and New moons based on phase peaks/troughs
    # NASA JSON structure usually has 'time', 'phase' (illumination), 'age'
    # We'll iterate and find local maxima (Full) and minima (New)
    
    for i in range(1, len(moon_data) - 1):
        prev_p = moon_data[i-1]['phase']
        curr_p = moon_data[i]['phase']
        next_p = moon_data[i+1]['phase']
        
        event_type = None
        if curr_p >= prev_p and curr_p > next_p and curr_p > 98.0:
            event_type = "full"
        elif curr_p <= prev_p and curr_p < next_p and curr_p < 2.0:
            event_type = "new"
        elif prev_p < 50.0 and curr_p >= 50.0:
            event_type = "first_quarter"
        elif prev_p > 50.0 and curr_p <= 50.0:
            event_type = "last_quarter"
            
        if event_type:
            # Convert UTC string to datetime object
            # Format ex: "01 Jan 2026 00:00 UT"
            utc_dt = datetime.strptime(moon_data[i]['time'], '%d %b %Y %H:%M UT')
            ist_dt = utc_dt + ist_offset
            date_key = ist_dt.date().isoformat()
            moon_phase_map[date_key] = {"type": event_type, "illumination": curr_p}

    # Fill in waxing/waning for days without events
    # We can use the 'age' field from the noon record of each day
    # Age 0-14.8 ~ Waxing, 14.8-29.5 ~ Waning
    for entry in moon_data:
        utc_dt = datetime.strptime(entry['time'], '%d %b %Y %H:%M UT')
        ist_dt = utc_dt + ist_offset
        
        # We pick a sample time near noon IST to determine the general phase for the day
        if ist_dt.hour == 12: 
            date_key = ist_dt.date().isoformat()
            if date_key not in moon_phase_map:
                m_type = "waning" if entry['age'] > 14.76 else "waxing"
                moon_phase_map[date_key] = {"type": m_type, "illumination": entry['phase']}

    # Holidays
    holidays = {}
    holidays_path = os.path.join(year_dir, f'holidays_{TARGET_YEAR}.json')
    
    if os.path.exists(holidays_path):
        with open(holidays_path, 'r', encoding='utf-8') as f:
            raw_holidays = json.load(f)
            for d_str, h_list in raw_holidays.items():
                holidays[date.fromisoformat(d_str)] = h_list
    else:
        print(f"Warning: {holidays_path} not found.")

    # --- Images ---
    img_dir = os.path.join(year_dir, 'img')
    images = []
    if os.path.exists(img_dir):
        images = sorted([f for f in os.listdir(img_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))])

    # --- Generation Loop ---
    
    months_data = []
    current_month_data = None
    
    delta = timedelta(days=1)
    curr = start_date

    while curr <= end_date:
        month_name = curr.strftime("%B").upper()
        
        # Start new month object if needed
        if current_month_data is None or current_month_data["month"] != month_name:
            if current_month_data:
                months_data.append(current_month_data)
            
            py_wd = curr.weekday()
            css_start_day = (py_wd + 1) % 7
            
            current_month_data = {
                "year": year,
                "month": month_name,
                "malMonthHeader": "", # Will populate later
                "startDayOfWeek": css_start_day,
                "days": [],
                "_mal_months_seen": [] # Temp storage
            }

            if images:
                img_idx = (curr.month - 1) % len(images)
                current_month_data["backgroundImage"] = f"img/{images[img_idx]}"

        # Get data from lookup
        lookup_key = f"{month_name}-{curr.day}"
        day_info = day_lookup.get(lookup_key, {})
        
        # Malayalam Data
        mal_month = day_info.get("malayalamMonth", "")
        mal_day = day_info.get("malayalamDay", "")
        star = day_info.get("naksatra", "")
        
        # Track seen mal months for header
        if mal_month and mal_month not in current_month_data["_mal_months_seen"]:
            current_month_data["_mal_months_seen"].append(mal_month)

        # Moon Phase from NASA Data
        date_str = curr.isoformat()
        moon_info = moon_phase_map.get(date_str, {"type": "waxing", "illumination": 50.0})

        # Day Object
        day_obj = {
            "date": curr.day,
            "malDate": str(mal_day),
            "star": star,
            "moon": moon_info["type"],
            "moon_illumination": moon_info["illumination"],
            "isSunday": curr.weekday() == 6
        }

        # Add Malayalam Month Name if it's the 1st
        if mal_day == 1 or curr.day == 1:
            day_obj["malMonth"] = mal_month

        # Add Holidays
        if curr in holidays:
            day_obj["holidays"] = holidays[curr]
            day_obj["isHoliday"] = True

        current_month_data["days"].append(day_obj)
        curr += delta

    # Append last month
    if current_month_data:
        months_data.append(current_month_data)

    # Post-process headers
    for m in months_data:
        seen = m.pop("_mal_months_seen")
        m["malMonthHeader"] = " - ".join(seen)

    # Output JSON
    output_file = os.path.join(year_dir, f'calendar-data-{TARGET_YEAR}.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({"year": TARGET_YEAR, "months": months_data}, f, ensure_ascii=False, indent=4)

if __name__ == "__main__":
    generate_calendar()
    print(f"Calendar data generated: calendar-data-{TARGET_YEAR}.json")
