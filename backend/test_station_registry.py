from station_registry import (
    get_station,
    get_all_stations,
    get_station_sensors,
    get_station_summary,
)


def run_tests():
    # Test 1: Retrieve registered station
    station = get_station(5628)
    assert station is not None
    assert station["city"] == "Visakhapatnam"
    print("Test 1: Station retrieval PASSED")

    # Test 2: Unknown station
    assert get_station(999999) is None
    print("Test 2: Unknown station handling PASSED")

    # Test 3: Sensor mapping
    sensors = get_station_sensors(5628)
    assert sensors["PM2.5"] == 12235460
    assert sensors["CO"] == 12235455
    print("Test 3: Sensor mapping PASSED")

    # Test 4: Station summary
    summary = get_station_summary(5628)
    assert summary["sensor_count"] == 6
    assert summary["is_pilot"] is True
    print("Test 4: Station summary PASSED")

    # Test 5: All stations
    stations = get_all_stations()
    assert len(stations) >= 1
    print("Test 5: Station listing PASSED")

    print("\nALL STATION REGISTRY TESTS PASSED!")


if __name__ == "__main__":
    run_tests()