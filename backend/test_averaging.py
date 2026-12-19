
from datetime import datetime, timezone, timedelta

from averaging import calculate_rolling_average


now = datetime(2026, 12, 19, 10, 0, tzinfo=timezone.utc)

records = []

for hour in range(1, 9):
    timestamp = now - timedelta(hours=8 - hour)

    records.append({
        "value": hour * 10,
        "coverage": {
            "percentCoverage": 100
        },
        "period": {
            "datetimeTo": {
                "utc": timestamp.isoformat()
            }
        }
    })


# TEST 1: Eight valid hourly records
result = calculate_rolling_average(
    records,
    window_hours=8,
    min_valid_hours=8,
    as_of=now
)

print("Test 1:", result)

assert result["valid_hours"] == 8
assert result["average"] == 45
assert result["status"] == "Average calculated"


# TEST 2: Insufficient valid records
result = calculate_rolling_average(
    records[:5],
    window_hours=8,
    min_valid_hours=8,
    as_of=now
)

print("\nTest 2:", result)

assert result["average"] is None
assert result["status"] == "Insufficient data"


# TEST 3: Reject low-coverage records
low_coverage_records = [
    {
        "value": 50,
        "coverage": {"percentCoverage": 50},
        "period": {
            "datetimeTo": {
                "utc": now.isoformat()
            }
        }
    }
]

result = calculate_rolling_average(
    low_coverage_records,
    window_hours=8,
    min_valid_hours=1,
    as_of=now
)

print("\nTest 3:", result)

assert result["valid_hours"] == 0
assert result["average"] is None


print("\nALL AVERAGING TESTS PASSED!")
