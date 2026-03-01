# API Possibilities for Calendar Data (2026)

This document outlines potential API endpoints to automate the retrieval of calendar data, specifically focusing on regional details for Kerala (India) and Munich (Bavaria, Germany).

## 1. Malayalam Calendar Data (Panchangam)

To get Tithi, Nakshatra, and Malayalam dates.

### **Kollavarsham API (Current Source)**
This is the source used for the current `malayalam-2026.json`. It provides the most accurate Malayalam calendar details including the specific Malayalam date and Nakshatra.

*   **Endpoint:** `https://api.aws.kollavarsham.org/years/2026?lang=ml`
*   **Data Provided:** Malayalam month, date, Nakshatra, Tithi, Sunrise/Sunset.
*   **Pros:** Open source, specifically designed for the Malayalam calendar system.

## 2. Public Holidays

We need to combine data sources to get accurate regional holidays for **Kerala (IN-KL)** and **Bavaria (DE-BY)** (Munich).

### **Option A: Calendarific (Best for Regional Filtering)**
Calendarific allows filtering by state/region (ISO 3166-2 codes), which is essential for Kerala and Bavaria specific holidays.

*   **Base URL:** `https://calendarific.com/api/v2/holidays`
*   **Kerala (India):**
    *   `?api_key={KEY}&country=IN&year=2026&location=in-kl`
    *   *Note:* `in-kl` targets Kerala specific holidays.
*   **Munich (Germany - Bavaria):**
    *   `?api_key={KEY}&country=DE&year=2026&location=de-by`
    *   *Note:* `de-by` targets Bavaria (Bayern), which includes Munich specific Catholic holidays like *Fronleichnam* (Corpus Christi) and *Allerheiligen* (All Saints).

### **Option B: Nager.Date (Free, Good for Germany)**
Completely free API, excellent for European sub-regions.

*   **Munich (Germany - Bavaria):**
    *   **Endpoint:** `https://date.nager.at/api/v3/publicholidays/2026/DE`
    *   **Logic:** The response includes a `counties` array for each holiday. You must filter for holidays where `counties` is null (national) or contains `DE-BY` (Bavaria).
*   **Kerala (India):**
    *   **Endpoint:** `https://date.nager.at/api/v3/publicholidays/2026/IN`
    *   **Limitation:** Often only covers federal holidays. Might miss specific Kerala festivals.

## 3. Moon Phase Data

### **NASA Scientific Visualization Studio (Current)**
Your current source is highly accurate for visual phases.

*   **Endpoint:** `https://svs.gsfc.nasa.gov/vis/a000000/a005500/a005587/mooninfo_2026.json`
*   **Pros:** Hourly resolution, includes "age" and "illumination" percentage.