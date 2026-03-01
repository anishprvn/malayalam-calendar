# Malayalam Calendar Generator

This project generates a comprehensive JSON dataset for a yearly calendar. It bridges cultures by combining Gregorian dates with the Malayalam calendar (Kollavarsham), while also integrating specific regional holidays for **Kerala, India** and **Munich (Bavaria), Germany**.

## Features

*   **Malayalam Calendar Details**: Includes Malayalam months, dates, and Nakshatra (Stars) for every day.
*   **Moon Phases**: Accurate moon phase data (New Moon, Full Moon, Waxing, Waning) calculated for Indian Standard Time (IST).
*   **Regional Holidays**: Automatically fetches and merges public holidays for:
    *   Kerala (IN-KL)
    *   Bavaria, Germany (DE-BY)
*   **Visuals**: Maps high-resolution cultural images to each month.

## Usage

1.  **Configuration**: Open `generate_calendar.py` and set the `TARGET_YEAR` variable (default is 2026).
2.  **Fetch Holidays**: Run the holiday fetcher to generate the holiday JSON.
    ```bash
    python3 fetch_holidays.py
    ```
3.  **Generate Calendar**: Run the main generation script.
    ```bash
    python3 generate_calendar.py
    ```
    This will output `calendar-data-{year}.json` in the year-specific folder (e.g., `2026/`).

## Data Sources & Attributions

This project relies on several open data sources and assets:

*   **Images**: High-resolution cultural images of Kerala are sourced from [Kerala Tourism](https://www.keralatourism.org/highresolutionimages/).
*   **Moon Phase Data**: Scientific visualization data provided by [NASA Scientific Visualization Studio](https://svs.gsfc.nasa.gov/).
*   **Public Holidays**: Holiday data fetched via the [Nager.Date API](https://date.nager.at/).
*   **Malayalam Calendar**: Panchangam data sourced from the [Kollavarsham API](https://kollavarsham.org/).