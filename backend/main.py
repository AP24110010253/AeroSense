
import os
import requests
from pathlib import Path
from datetime import datetime, timezone

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# Load environment variables
load_dotenv(Path(__file__).parent / ".env")

API_KEY = os.getenv("OPENAQ_API_KEY")

LOCATION_ID = 5628
BASE_URL = "https://api.openaq.org/v3"

app = FastAPI(
    title="Clear Air Window API",
    description="Visakhapatnam Air Quality Intelligence",
    version="1.0"
)

# Allow React frontend to communicate with Python backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def fetch_openaq(endpoint):
    if not API_KEY:
        raise HTTPException(
            status_code=500,
            detail="OpenAQ API key is not configured."
        )

    url = f"{BASE_URL}{endpoint}"

    try:
        response = requests.get(
            url,
            headers={"X-API-Key": API_KEY},
            timeout=20
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        raise HTTPException(
            status_code=502,
            detail=f"OpenAQ request failed: {str(error)}"
        )


@app.get("/")
def home():
    return {
        "project": "Clear Air Window",
        "status": "Backend running",
        "location": "Visakhapatnam"
    }


@app.get("/api/air-quality")
def get_air_quality():

    # Fetch station information
    location_data = fetch_openaq(
        f"/locations/{LOCATION_ID}"
    )

    station = location_data["results"][0]

    # Map sensor IDs to pollutant names and units
    sensor_map = {}

    for sensor in station.get("sensors", []):
        parameter = sensor.get("parameter", {})

        sensor_map[sensor.get("id")] = {
            "name": parameter.get("displayName", "Unknown"),
            "unit": parameter.get("units", "")
        }

    # Fetch latest measurements
    latest_data = fetch_openaq(
        f"/locations/{LOCATION_ID}/latest?limit=100"
    )

    measurements = []

    for item in latest_data.get("results", []):
        sensor = sensor_map.get(item.get("sensorsId"), {})

        measurements.append({
            "parameter": sensor.get("name", "Unknown"),
            "value": item.get("value"),
            "unit": sensor.get("unit", ""),
            "timestamp": item.get("datetime", {}).get("local"),
            "sensor_id": item.get("sensorsId")
        })

    return {
        "project": "Clear Air Window",
        "station": station.get("name"),
        "location_id": LOCATION_ID,
        "coordinates": station.get("coordinates"),
        "measurements": measurements,
        "measurement_count": len(measurements),
        "source": "OpenAQ",
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "data_type": "Measured observations",
        "aqi": None,
        "aqi_status": "Not calculated yet"
    }
