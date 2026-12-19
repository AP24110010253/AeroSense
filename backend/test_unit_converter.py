
from unit_converter import (
    convert_concentration,
    normalize_aqi_measurement
)


# Test 1: µg/m³ to mg/m³
assert convert_concentration(1000, "µg/m³", "mg/m³") == 1.0

# Test 2: mg/m³ to µg/m³
assert convert_concentration(1, "mg/m³", "µg/m³") == 1000

# Test 3: CO normalization
co = normalize_aqi_measurement(
    "CO",
    860,
    "µg/m³"
)

assert co["value"] == 0.86
assert co["unit"] == "mg/m³"

# Test 4: PM2.5 normalization
pm25 = normalize_aqi_measurement(
    "PM2.5",
    73,
    "µg/m³"
)

assert pm25["value"] == 73
assert pm25["unit"] == "µg/m³"

# Test 5: Unsupported conversion
try:
    convert_concentration(10, "ppm", "mg/m³")
    raise AssertionError("Unsupported conversion was accepted.")
except ValueError:
    pass


print("Unit conversion tests: PASSED")
print("CO conversion: 860 µg/m³ =", co["value"], "mg/m³")
print("ALL UNIT CONVERSION TESTS PASSED!")
