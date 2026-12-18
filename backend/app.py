
import os
import json
import urllib.request
from pathlib import Path
from urllib.error import HTTPError, URLError

from dotenv import load_dotenv

# Load API key
load_dotenv(Path(__file__).parent / ".env")
API_KEY = os.getenv("OPENAQ_API_KEY")

if not API_KEY:
    print("ERROR: OpenAQ API key not found.")
    raise SystemExit(1)

# Verified Visakhapatnam monitoring station
LOCATION_ID = 5628

BASE_URL = "https://api.openaq.org/v3"

def fetch_openaq(endpoint):
    url = f"{BASE_URL}{endpoint}"

    request = urllib.request.Request(
        url,
        headers={"X-API-Key": API_KEY}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode())


try:
    print("\n========== CLEAR AIR WINDOW ==========")
    print("Connecting to OpenAQ...")
    
    # Get station and its sensor information
    location_data = fetch_openaq(
        f"/locations/{LOCATION_ID}"
    )

    station = location_data["results"][0]

    # Create sensor ID to pollutant mapping
    sensor_names = {}

    for sensor in station.get("sensors", []):
        sensor_id = sensor.get("id")
        parameter = sensor.get("parameter", {})

        sensor_names[sensor_id] = {
            "name": parameter.get("displayName", "Unknown"),
            "unit": parameter.get("units", "")
        }

    # Retrieve latest readings
    latest_data = fetch_openaq(
        f"/locations/{LOCATION_ID}/latest?limit=100"
    )

    readings = latest_data.get("results", [])

    print("\nStation:", station.get("name"))
    print("Location ID:", LOCATION_ID)
    print("Latest measurement records:", len(readings))
    print("\n---------- LATEST READINGS ----------")

    if not readings:
        print("No latest measurements returned.")
    else:
        for reading in readings:
            sensor_id = reading.get("sensorsId")
            sensor = sensor_names.get(sensor_id, {})

            pollutant = sensor.get("name", "Unknown")
            unit = sensor.get("unit", "")
            value = reading.get("value")
            timestamp = reading.get("datetime", {}).get("local", "Unknown")

            print(f"\nParameter: {pollutant}")
            print(f"Value: {value} {unit}")
            print(f"Recorded at: {timestamp}")
            print(f"Sensor ID: {sensor_id}")

    print("\n=====================================")
    print("OpenAQ data retrieval completed.")

except HTTPError as error:
    print("\nOpenAQ HTTP Error:", error.code)
    print(error.read().decode())

except URLError as error:
    print("\nConnection Error:", error.reason)

except Exception as error:
    print("\nUnexpected Error:", error)
