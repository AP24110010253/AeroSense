
from aqi import (
    calculate_sub_index,
    calculate_cpcb_aqi,
    get_aqi_category
)


# TEST 1: PM2.5 sub-index
result = calculate_sub_index("PM2.5", 30)
print("PM2.5 sub-index:", result)
assert result == 50


# TEST 2: PM10 sub-index
result = calculate_sub_index("PM10", 100)
print("PM10 sub-index:", result)
assert result == 100


# TEST 3: Overall AQI calculation
measurements = {
    "PM2.5": {
        "value": 30,
        "unit": "µg/m³",
        "averaging_hours": 24,
        "valid_hours": 24
    },
    "PM10": {
        "value": 100,
        "unit": "µg/m³",
        "averaging_hours": 24,
        "valid_hours": 24
    },
    "NO2": {
        "value": 40,
        "unit": "µg/m³",
        "averaging_hours": 24,
        "valid_hours": 24
    }
}

result = calculate_cpcb_aqi(measurements)

print("\nOverall AQI result:")
print(result)

assert result["aqi"] == 100
assert result["category"] == "Satisfactory"


# TEST 4: Insufficient data
result = calculate_cpcb_aqi({
    "PM2.5": {
        "value": 30,
        "unit": "µg/m³",
        "averaging_hours": 1,
        "valid_hours": 1
    }
})

assert result["aqi"] is None
print("\nInsufficient-data test: PASSED")


# TEST 5: PM2.5 breakpoint boundaries
pm25_tests = {
    0: 0,
    30: 50,
    60: 100,
    90: 200,
    120: 300,
    250: 400,
    251: 500
}

for concentration, expected in pm25_tests.items():
    actual = calculate_sub_index("PM2.5", concentration)
    assert actual == expected, (
        f"PM2.5 {concentration}: expected {expected}, got {actual}"
    )

print("PM2.5 boundary tests: PASSED")


# TEST 6: PM10 breakpoint boundaries
pm10_tests = {
    0: 0,
    50: 50,
    100: 100,
    250: 200,
    350: 300,
    430: 400,
    431: 500
}

for concentration, expected in pm10_tests.items():
    actual = calculate_sub_index("PM10", concentration)
    assert actual == expected, (
        f"PM10 {concentration}: expected {expected}, got {actual}"
    )

print("PM10 boundary tests: PASSED")


# TEST 7: AQI category boundaries
category_tests = {
    50: "Good",
    51: "Satisfactory",
    100: "Satisfactory",
    101: "Moderate",
    200: "Moderate",
    201: "Poor",
    300: "Poor",
    301: "Very Poor",
    400: "Very Poor",
    401: "Severe",
    500: "Severe"
}

for value, expected in category_tests.items():
    actual = get_aqi_category(value)
    assert actual == expected, (
        f"AQI {value}: expected {expected}, got {actual}"
    )

print("AQI category boundary tests: PASSED")


print("\nALL AQI TESTS PASSED!")
