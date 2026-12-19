
from datetime import datetime, timezone, timedelta

from activity_recommendations import (
    generate_activity_recommendations,
    get_activity_decision,
    check_data_freshness,
)


NOW = datetime.now(timezone.utc)

FRESH_TIME = NOW.isoformat()

AQI_RESULT = {
    "aqi": 197,
    "category": "Moderate",
    "status": "Calculated",
    "dominant_pollutant": "PM2.5",
    "sub_indices": {
        "PM2.5": 197,
        "PM10": 170,
        "NO2": 128,
    },
}

POLLUTANT_DETAILS = {
    "PM2.5": {
        "average": 89.19,
        "unit": "µg/m³",
    }
}


# Test 1: Current AQI recommendation
result = generate_activity_recommendations(
    AQI_RESULT,
    POLLUTANT_DETAILS,
    FRESH_TIME,
    now=NOW,
)

assert result["status"] == "Generated"
assert result["aqi"] == 197
assert result["dominant_pollutant"] == "PM2.5"

print("Test 1: Live AQI recommendations PASSED")


# Test 2: Strenuous activity at Moderate AQI
decision = get_activity_decision(197, "running")

assert decision["decision"] == "Reduce intensity"

print("Test 2: Running caution PASSED")


# Test 3: Sensitive group at Moderate AQI
decision = get_activity_decision(
    197,
    "cricket",
    vulnerable=True
)

assert decision["decision"] == "Avoid strenuous activity"

print("Test 3: Sensitive group caution PASSED")


# Test 4: Severe AQI
decision = get_activity_decision(450, "walking")

assert decision["decision"] == "Stay indoors"

print("Test 4: Severe AQI restriction PASSED")


# Test 5: Stale data
old_time = (
    NOW - timedelta(hours=4)
).isoformat()

result = generate_activity_recommendations(
    AQI_RESULT,
    POLLUTANT_DETAILS,
    old_time,
    now=NOW,
)

assert result["status"] == "Unavailable"
assert result["activities"] == {}

print("Test 5: Stale data protection PASSED")


# Test 6: Insufficient AQI data
invalid_aqi = {
    "aqi": None,
    "status": "Insufficient data",
}

result = generate_activity_recommendations(
    invalid_aqi,
    {},
    FRESH_TIME,
    now=NOW,
)

assert result["status"] == "Unavailable"

print("Test 6: Insufficient data protection PASSED")


print("\nALL ACTIVITY RECOMMENDATION TESTS PASSED!")
