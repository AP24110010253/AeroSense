
import os
import requests

from pathlib import Path
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

API_KEY = os.getenv("OPENAQ_API_KEY")
BASE_URL = "https://api.openaq.org/v3"

SENSORS = {
    "CO": 12235455,
    "NO2": 12235457,
    "O3": 12235458,
    "PM10": 12235459,
    "PM2.5": 12235460,
    "SO2": 12235462,
}

end_time = datetime.now(timezone.utc)
start_time = end_time - timedelta(hours=24)

headers = {"X-API-Key": API_KEY}

print("AEROSENSE - 24 HOUR DATA AUDIT")
print("From:", start_time.isoformat())
print("To:", end_time.isoformat())

for pollutant, sensor_id in SENSORS.items():

    response = requests.get(
        f"{BASE_URL}/sensors/{sensor_id}/hours",
        headers=headers,
        params={
            "datetime_from": start_time.isoformat(),
            "datetime_to": end_time.isoformat(),
            "limit": 100,
            "page": 1
        },
        timeout=20
    )

    response.raise_for_status()

    records = response.json().get("results", [])

    records.sort(
        key=lambda x: (
            x.get("period", {})
             .get("datetimeTo", {})
             .get("utc", "")
        )
    )

    print("\n" + "=" * 55)
    print(f"POLLUTANT: {pollutant}")
    print(f"SENSOR: {sensor_id}")
    print(f"TOTAL RECORDS: {len(records)}")

    valid_records = [
        record for record in records
        if record.get("value") is not None
        and record.get("coverage") is not None
        and record["coverage"].get("percentCoverage", 0) > 0
    ]

    print(f"Records with values and coverage: {len(valid_records)}")

    if not records:
        print("No records available.")
        continue

    print("\nOLDEST RECORD:")
    print(records[0])

    print("\nNEWEST RECORD:")
    print(records[-1])

    print("\nHOURLY COVERAGE SUMMARY:")

    for record in records:
        period = record.get("period", {})
        coverage = record.get("coverage", {})

        timestamp = (
            period.get("datetimeTo", {}).get("local")
        )

        print(
            timestamp,
            "| Value:", record.get("value"),
            "| Coverage:", coverage.get("percentCoverage"),
            "| Observed:", coverage.get("observedCount"),
            "/", coverage.get("expectedCount")
        )

print("\n24 HOUR AUDIT COMPLETE")
