import json
from pathlib import Path

import duckdb
import requests


def extract(start_date, end_date):
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": 40.74,
        "longitude": -74.17,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": "America/New_York",
    }

    response = requests.get(url, params=params)
    response.raise_for_status()
    data = response.json()

    raw_dir = Path("data/raw")
    raw_dir.mkdir(parents=True, exist_ok=True)

    output_file = raw_dir / f"weather_{start_date}_to_{end_date}.json"
    output_file.write_text(json.dumps(data, indent=2))

    print(f"Saved {len(data['daily']['time'])} days to {output_file}")

    return output_file


def transform(raw_file):
    data = json.loads(raw_file.read_text())
    daily = data["daily"]

    rows = []

    for i in range(len(daily["time"])):
        row = {
            "date": daily["time"][i],
            "temp_max_c": daily["temperature_2m_max"][i],
            "temp_min_c": daily["temperature_2m_min"][i],
            "precipitation_mm": daily["precipitation_sum"][i],
        }
        rows.append(row)

    print(f"Transformed {len(rows)} rows")

    return rows


def load(rows):
    con = duckdb.connect("data/weather.duckdb")

    con.execute("""
        CREATE TABLE IF NOT EXISTS daily_weather (
            date DATE PRIMARY KEY,
            temp_max_c DOUBLE,
            temp_min_c DOUBLE,
            precipitation_mm DOUBLE
        )
    """)

    for row in rows:
        con.execute(
            "INSERT OR REPLACE INTO daily_weather VALUES (?, ?, ?, ?)",
            [row["date"], row["temp_max_c"], row["temp_min_c"], row["precipitation_mm"]],
        )

    count = con.execute("SELECT COUNT(*) FROM daily_weather").fetchone()[0]
    print(f"daily_weather now has {count} rows")

    con.close() 


if __name__ == "__main__":
    start_date = "2026-11-08"
    end_date = "2026-11-14"

    raw_file = extract(start_date, end_date)
    rows = transform(raw_file)
    load(rows)