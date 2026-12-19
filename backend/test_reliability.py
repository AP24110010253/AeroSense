
from datetime import datetime, timezone, timedelta

from reliability import (
    calculate_freshness,
    calculate_completeness,
    calculate_hourly_coverage,
    calculate_reliability,
)


def run_tests():

    now = datetime(2026, 12, 19, 10, 0, tzinfo=timezone.utc)

    # Test 1: Fresh data
    result = calculate_freshness(
        now - timedelta(hours=1),
        now=now
    )
    assert result["status"] == "Fresh"
    print("Test 1: Freshness PASSED")

    # Test 2: Stale data
    result = calculate_freshness(
        now - timedelta(hours=5),
        now=now
    )
    assert result["status"] == "Stale"
    print("Test 2: Stale data detection PASSED")

    # Test 3: Future timestamp
    result = calculate_freshness(
        now + timedelta(hours=1),
        now=now
    )
    assert result["status"] == "Invalid"
    print("Test 3: Future timestamp protection PASSED")

    # Test 4: Pollutant completeness
    details = {
        pollutant: {
            "average": 50,
            "status": "Average calculated",
            "valid_hours": 18,
            "window_hours": 24
        }
        for pollutant in [
            "CO", "NO2", "O3", "PM10", "PM2.5", "SO2"
        ]
    }

    result = calculate_completeness(details)
    assert result["completeness_percentage"] == 100
    print("Test 4: Pollutant completeness PASSED")

    # Test 5: Missing pollutant
    details["SO2"]["average"] = None

    result = calculate_completeness(details)
    assert result["available_pollutants"] == 5
    assert result["completeness_percentage"] == round(5 / 6 * 100, 2)
    print("Test 5: Missing pollutant detection PASSED")

    # Test 6: Hourly coverage
    result = calculate_hourly_coverage(details)

    assert (
        result["pollutant_coverage"]["PM2.5"]["coverage_percentage"]
        == 75
    )

    print("Test 6: Hourly coverage PASSED")

    # Test 7: Overall reliability
    details["SO2"]["average"] = 50

    result = calculate_reliability(
        calculation_time=now.isoformat(),
        pollutant_details=details,
        now=now
    )

    assert result["status"] == "High"
    assert result["reliability_score"] == 90

    print("Test 7: Overall reliability PASSED")

    print("\nALL RELIABILITY TESTS PASSED!")


if __name__ == "__main__":
    run_tests()
