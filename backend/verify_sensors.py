
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

API_KEY = os.getenv("OPENAQ_API_KEY")

url = "https://api.openaq.org/v3/locations/5628"

response = requests.get(
    url,
    headers={"X-API-Key": API_KEY},
    timeout=20
)

response.raise_for_status()

station = response.json()["results"][0]

print("STATION:", station.get("name"))
print("\nCOMPLETE SENSOR CATALOGUE\n")

for sensor in station.get("sensors", []):
    parameter = sensor.get("parameter", {})

    print({
        "sensor_id": sensor.get("id"),
        "parameter": parameter.get("name"),
        "display_name": parameter.get("displayName"),
        "units": parameter.get("units")
    })
