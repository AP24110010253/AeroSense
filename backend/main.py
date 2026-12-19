import os
import math
import requests
from pathlib import Path
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from averaging import calculate_pollutant_average
from aqi import calculate_cpcb_aqi
from unit_converter import normalize_aqi_measurement
from activity_recommendations import generate_activity_recommendations
from station_registry import get_station, get_all_stations, get_station_summary, get_stations_by_city
from reliability import calculate_reliability

load_dotenv(Path(__file__).parent / ".env")
API_KEY = os.getenv("OPENAQ_API_KEY")
BASE_URL = "https://api.openaq.org/v3"
SOURCE_UNIT = "µg/m³"
FRESHNESS_LIMIT_HOURS = 2
AQI_POLLUTANTS = ("PM2.5", "PM10", "NO2", "SO2", "O3", "CO")

app = FastAPI(title="AeroSense API", description="Location-Aware Environmental Intelligence", version="3.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

ALIASES = {"pm2.5":"PM2.5", "pm25":"PM2.5", "pm10":"PM10", "no2":"NO2", "no₂":"NO2", "so2":"SO2", "so₂":"SO2", "o3":"O3", "o₃":"O3", "co":"CO", "nh3":"NH3"}

def fetch_openaq(endpoint, params=None):
    if not API_KEY:
        raise HTTPException(status_code=500, detail="OPENAQ_API_KEY is missing from backend/.env")
    try:
        response = requests.get(f"{BASE_URL}{endpoint}", headers={"X-API-Key": API_KEY}, params=params, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"OpenAQ request failed: {exc}")

def require_registered_station(location_id):
    station = get_station(location_id)
    if not station:
        raise HTTPException(status_code=404, detail=f"Station {location_id} is not in the AeroSense approved registry.")
    return station

def fetch_location(location_id):
    payload = fetch_openaq(f"/locations/{location_id}")
    rows = payload.get("results") or []
    if not rows:
        raise HTTPException(status_code=404, detail=f"OpenAQ location {location_id} was not found.")
    return rows[0]

def canonical_pollutant(parameter):
    if not isinstance(parameter, dict):
        return None
    for raw in (parameter.get("name"), parameter.get("displayName"), parameter.get("description")):
        if not raw:
            continue
        label = str(raw).strip().lower()
        for alias, canonical in ALIASES.items():
            if label == alias or label.startswith(alias + " "):
                return canonical
    return None

def get_sensor_map(location):
    """Resolve this station's own sensor IDs from its current OpenAQ catalogue."""
    mapped = {}
    for sensor in location.get("sensors") or []:
        pollutant = canonical_pollutant(sensor.get("parameter") or {})
        sensor_id = sensor.get("id")
        if pollutant in AQI_POLLUTANTS and sensor_id is not None and pollutant not in mapped:
            mapped[pollutant] = int(sensor_id)
    return mapped

def fetch_hourly_records(sensor_id, start_time, end_time):
    params = {"datetime_from": start_time.isoformat().replace("+00:00", "Z"), "datetime_to": end_time.isoformat().replace("+00:00", "Z"), "limit": 1000, "page": 1}
    records = []
    while True:
        payload = fetch_openaq(f"/sensors/{sensor_id}/hours", params)
        batch = payload.get("results") or []
        records.extend(batch)
        found = (payload.get("meta") or {}).get("found")
        try:
            total = int(found) if found is not None else None
        except (TypeError, ValueError):
            total = None
        if not batch or total is None or len(records) >= total or len(batch) < params["limit"]:
            break
        params["page"] += 1
    return records

def get_latest_observation_time(records):
    stamps = []
    for record in records:
        raw = (((record.get("period") or {}).get("datetimeTo") or {}).get("utc"))
        if not raw:
            continue
        try:
            stamp = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            if stamp.tzinfo is not None:
                stamps.append(stamp.astimezone(timezone.utc))
        except (ValueError, TypeError):
            pass
    return max(stamps) if stamps else None

def calculate_station_data(location_id):
    config = require_registered_station(location_id)
    location = fetch_location(location_id)
    sensor_map = get_sensor_map(location)
    as_of = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    measurements, details, latest_times = {}, {}, []

    for pollutant in AQI_POLLUTANTS:
        sensor_id = sensor_map.get(pollutant)
        window = 8 if pollutant in ("CO", "O3") else 24
        expected_unit = "mg/m³" if pollutant == "CO" else "µg/m³"
        if sensor_id is None:
            measurements[pollutant] = {"value": None, "unit": expected_unit, "averaging_hours": window, "valid_hours": 0}
            details[pollutant] = {"sensor_id": None, "average": None, "unit": expected_unit, "window_hours": window, "valid_hours": 0, "required_hours": 6 if window == 8 else 16, "status": "Sensor unavailable", "latest_observation_time": None}
            continue
        records = fetch_hourly_records(sensor_id, as_of - timedelta(hours=window), as_of)
        latest = get_latest_observation_time(records)
        if latest:
            latest_times.append(latest)
        average = calculate_pollutant_average(pollutant, records, as_of=as_of)
        raw_average = average.get("average")
        normalized = None
        if raw_average is not None:
            try:
                converted = normalize_aqi_measurement(pollutant, raw_average, SOURCE_UNIT)
                normalized, expected_unit = converted["value"], converted["unit"]
            except (ValueError, TypeError, KeyError) as exc:
                average["status"] = "Unit conversion failed"
                average["message"] = str(exc)
        measurements[pollutant] = {"value": normalized, "unit": expected_unit, "averaging_hours": window, "valid_hours": average.get("valid_hours", 0)}
        details[pollutant] = {"sensor_id": sensor_id, "average": normalized, "unit": expected_unit, "window_hours": window, "valid_hours": average.get("valid_hours", 0), "missing_hours": average.get("missing_hours"), "required_hours": average.get("required_hours", 6 if window == 8 else 16), "status": average.get("status"), "message": average.get("message"), "rejected_records": average.get("rejected_records"), "latest_observation_time": latest.isoformat() if latest else None}

    aqi_result = calculate_cpcb_aqi(measurements)
    # Conservative station freshness: the oldest latest-observation among pollutants
    # that actually contributed a usable average.
    contributing_times = [datetime.fromisoformat(d["latest_observation_time"]) for d in details.values() if d.get("average") is not None and d.get("latest_observation_time")]
    station_latest = min(contributing_times) if contributing_times else None
    age_hours = round((datetime.now(timezone.utc) - station_latest).total_seconds() / 3600, 2) if station_latest else None
    fresh = age_hours is not None and age_hours <= FRESHNESS_LIMIT_HOURS
    aqi_calculated = aqi_result.get("status") == "Calculated"
    reliability = calculate_reliability(calculation_time=station_latest.isoformat() if station_latest else None, pollutant_details=details)
    return {"config": config, "location": location, "sensor_map": sensor_map, "as_of": as_of, "measurements": measurements, "pollutant_details": details, "aqi_result": aqi_result, "latest_observation_time": station_latest.isoformat() if station_latest else None, "observation_age_hours": age_hours, "fresh": fresh, "aqi_calculated": aqi_calculated, "reliability": reliability}

@app.get("/")
def home():
    return {"project": "AeroSense", "status": "Backend running", "version": "3.0", "registered_cities": len(get_stations_by_city()), "registered_stations": len(get_all_stations())}

@app.get("/api/cities")
def list_cities():
    grouped = get_stations_by_city()
    return {"project": "AeroSense", "cities": [{"city": city, "state": rows[0]["state"], "station_count": len(rows), "stations": rows} for city, rows in sorted(grouped.items())]}

@app.get("/api/stations")
def list_stations(city: str | None = None):
    rows = get_all_stations()
    if city:
        rows = [row for row in rows if row["city"].casefold() == city.casefold()]
    return {"project": "AeroSense", "total_stations": len(rows), "stations": rows}

@app.get("/api/stations/{location_id}/verify")
def verify_station(location_id: int):
    # Verification can be run on a registered station only; use /discover for new candidates.
    result = calculate_station_data(location_id)
    status = "Verified registered station" if result["aqi_calculated"] and result["fresh"] else ("Stale data" if result["observation_age_hours"] is not None and not result["fresh"] else "Insufficient data")
    return {"project": "AeroSense", "location_id": location_id, "station": result["config"]["name"], "city": result["config"]["city"], "sensor_map": result["sensor_map"], "verification": {"status": status, "eligible_for_aqi_calculation": result["aqi_calculated"], "fresh_within_2_hours": result["fresh"], "observation_age_hours": result["observation_age_hours"], "latest_observation_time": result["latest_observation_time"], "available_aqi_pollutants": [k for k,v in result["measurements"].items() if v.get("value") is not None], "available_aqi_pollutant_count": sum(v.get("value") is not None for v in result["measurements"].values())}, "aqi_result": result["aqi_result"], "pollutant_details": result["pollutant_details"], "methodology_note": "Configured AeroSense hourly-data eligibility check; not CPCB station accreditation or certification."}

@app.get("/api/stations/{location_id}")
def station_details(location_id: int):
    station = get_station_summary(location_id)
    if not station:
        raise HTTPException(status_code=404, detail="Station is not registered.")
    return {"project": "AeroSense", "station": station}

@app.get("/api/air-quality")
def get_air_quality(location_id: int = Query(5628)):
    config = require_registered_station(location_id)
    location = fetch_location(location_id)
    sensor_map = get_sensor_map(location)
    latest = fetch_openaq(f"/locations/{location_id}/latest", {"limit": 100})
    sensor_labels = {}
    for sensor in location.get("sensors") or []:
        sid = sensor.get("id")
        param = sensor.get("parameter") or {}
        sensor_labels[sid] = {"name": param.get("displayName") or param.get("name") or "Unknown", "unit": param.get("units") or ""}
    rows = []
    for item in latest.get("results") or []:
        meta = sensor_labels.get(item.get("sensorsId"), {})
        rows.append({"parameter": meta.get("name", "Unknown"), "value": item.get("value"), "unit": meta.get("unit", ""), "timestamp": (item.get("datetime") or {}).get("local"), "sensor_id": item.get("sensorsId")})
    return {"project": "AeroSense", "station": config["name"], "city": config["city"], "location_id": location_id, "coordinates": location.get("coordinates") or {"latitude": config["latitude"], "longitude": config["longitude"]}, "measurements": rows, "measurement_count": len(rows), "source": "OpenAQ", "retrieved_at": datetime.now(timezone.utc).isoformat(), "data_type": "Latest measured observations", "sensor_map": sensor_map}

@app.get("/api/aqi")
def get_aqi(location_id: int = Query(5628)):
    result = calculate_station_data(location_id)
    return {"project": "AeroSense", "station": result["config"]["name"], "city": result["config"]["city"], "location_id": location_id, "coordinates": result["location"].get("coordinates"), "source": "OpenAQ hourly averages", "calculation_time": datetime.now(timezone.utc).isoformat(), "averaging_reference_time": result["as_of"].isoformat(), "latest_observation_time": result["latest_observation_time"], "observation_age_hours": result["observation_age_hours"], "data_freshness": "Fresh" if result["fresh"] else "Stale or unavailable", "aqi_result": result["aqi_result"], "pollutant_details": result["pollutant_details"], "sensor_map": result["sensor_map"], "reliability": result["reliability"], "methodology_note": "AeroSense implementation thresholds are provisional and require validation against official CPCB methodology. This output is not an official CPCB AQI feed."}

@app.get("/api/reliability")
def get_reliability(location_id: int = Query(5628)):
    result = calculate_station_data(location_id)
    return {"project": "AeroSense", "station": result["config"]["name"], "city": result["config"]["city"], "location_id": location_id, "reliability": result["reliability"], "fresh": result["fresh"], "observation_age_hours": result["observation_age_hours"]}

@app.get("/api/recommendations")
def get_recommendations(location_id: int = Query(5628)):
    result = calculate_station_data(location_id)
    if not result["fresh"] or not result["aqi_calculated"]:
        recommendations = {"status": "Unavailable", "message": "Recommendations are withheld because the station data is stale or insufficient.", "activities": {}, "disclaimer": "General decision support only; not medical advice or a guarantee of safety."}
    else:
        recommendations = generate_activity_recommendations(aqi_result=result["aqi_result"], pollutant_details=result["pollutant_details"], calculation_time=datetime.now(timezone.utc).isoformat())
    return {"project": "AeroSense", "station": result["config"]["name"], "city": result["config"]["city"], "location_id": location_id, "recommendations": recommendations}

@app.get("/api/stations/discover")
def discover_stations(latitude: float = Query(..., ge=-90, le=90), longitude: float = Query(..., ge=-180, le=180), radius_km: int = Query(10, ge=1, le=25), limit: int = Query(100, ge=1, le=1000)):
    payload = fetch_openaq("/locations", {"coordinates": f"{latitude:.5f},{longitude:.5f}", "radius": radius_km * 1000, "limit": limit, "page": 1})
    registered = {s["location_id"] for s in get_all_stations()}
    found = []
    for loc in payload.get("results") or []:
        coord = loc.get("coordinates") or {}
        lat, lon = coord.get("latitude"), coord.get("longitude")
        if lat is None or lon is None: continue
        p1,p2=math.radians(latitude),math.radians(float(lat)); dl=math.radians(float(lon)-longitude); dp=p2-p1
        a=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
        distance=6371*2*math.asin(math.sqrt(a))
        sensors=loc.get("sensors") or []
        labels=sorted({((s.get("parameter") or {}).get("displayName") or (s.get("parameter") or {}).get("name") or "") for s in sensors} - {""})
        found.append({"location_id":loc.get("id"),"name":loc.get("name"),"coordinates":coord,"distance_km":round(distance,2),"provider":(loc.get("provider") or {}).get("name"),"owner":(loc.get("owner") or {}).get("name"),"sensor_count":len(sensors),"available_parameters":labels,"is_registered":loc.get("id") in registered})
    found.sort(key=lambda x:x["distance_km"])
    return {"project":"AeroSense","search_center":{"latitude":latitude,"longitude":longitude},"search_radius_km":radius_km,"total_returned":len(found),"total_found_by_source":(payload.get("meta") or {}).get("found"),"stations":found,"note":"Discovery metadata is not live-data verification. Register a station only after reviewing its sensor catalogue and hourly-data eligibility."}
