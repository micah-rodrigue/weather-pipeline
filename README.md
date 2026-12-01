# Weather pipeline

A small ETL pipeline that pulls daily weather data from the Open-Meteo archive API, reshapes it, and loads it into a DuckDB database.

## What it does

- **Extract:** calls the Open-Meteo API for a date range and saves the raw JSON response to `data/raw/`
- **Transform:** converts the API's one-list-per-field format into one row per day with clear column names
- **Load:** upserts rows into a `daily_weather` table keyed on date, so reruns and overlapping date ranges never create duplicates

## Run it

1. `python3 -m venv .venv`
2. `source .venv/bin/activate`
3. `pip install -r requirements.txt`
4. Set `start_date` and `end_date` at the bottom of `pipeline.py`
5. `python pipeline.py`

## Stack

Python, requests, DuckDB

## Roadmap

- Data quality checks
- PySpark and Delta Lake transform
- Scheduling with Airflow
- Deploy to AWS (S3, Glue, Athena)