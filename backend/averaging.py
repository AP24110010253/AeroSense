
from datetime import datetime, timedelta, timezone
from statistics import mean


POLLUTANT_CONFIG = {
    "PM2.5": {"window": 24, "minimum": 16},
    "PM10":  {"window": 24, "minimum": 16},
    "NO2":   {"window": 24, "minimum": 16},
    "SO2":   {"window": 24, "minimum": 16},
    "NH3":   {"window": 24, "minimum": 16},
    "CO":    {"window": 8, "minimum": 6},
    "O3":    {"window": 8, "minimum": 6},
}


def calculate_rolling_average(
    records,
    window_hours,
    min_valid_hours,
    as_of=None,
    minimum_coverage=75
):
    if as_of is None:
        as_of = datetime.now(timezone.utc)

    if as_of.tzinfo is None:
        raise ValueError("as_of must include a timezone.")

    if not 1 <= min_valid_hours <= window_hours:
        raise ValueError("Invalid minimum valid-hour requirement.")

    window_start = as_of - timedelta(hours=window_hours)

    valid_records = {}
    rejected = []

    for record in records:
        period = record.get("period") or {}
        datetime_to = period.get("datetimeTo") or {}
        timestamp_text = datetime_to.get("utc")

        if not timestamp_text:
            rejected.append("Missing timestamp")
            continue

        try:
            timestamp = datetime.fromisoformat(
                timestamp_text.replace("Z", "+00:00")
            )
        except ValueError:
            rejected.append("Invalid timestamp")
            continue

        if timestamp.tzinfo is None:
            rejected.append("Timestamp has no timezone")
            continue

        if timestamp <= window_start or timestamp > as_of:
            continue

        if timestamp in valid_records:
            rejected.append("Duplicate timestamp")
            continue

        value = record.get("value")
        coverage = record.get("coverage") or {}
        percentage = coverage.get("percentCoverage", 0)

        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or value < 0
        ):
            rejected.append("Invalid measurement")
            continue

        if not isinstance(percentage, (int, float)):
            rejected.append("Invalid coverage")
            continue

        if percentage < minimum_coverage:
            rejected.append("Insufficient hourly coverage")
            continue

        valid_records[timestamp] = value

    valid_hours = len(valid_records)
    missing_hours = max(0, window_hours - valid_hours)

    result = {
        "window_hours": window_hours,
        "valid_hours": valid_hours,
        "missing_hours": missing_hours,
        "required_hours": min_valid_hours,
        "rejected_records": len(rejected),
        "average": None,
        "status": "Insufficient data"
    }

    if valid_hours < min_valid_hours:
        result["message"] = (
            "Not enough valid hourly records."
        )
        return result

    result["average"] = round(
        mean(valid_records.values()), 2
    )
    result["status"] = "Average calculated"
    result["message"] = (
        "Configured data threshold satisfied. "
        "Official CPCB eligibility must be verified separately."
    )

    return result


def calculate_pollutant_average(
    pollutant,
    records,
    as_of=None
):
    if pollutant not in POLLUTANT_CONFIG:
        raise ValueError(f"Unsupported pollutant: {pollutant}")

    config = POLLUTANT_CONFIG[pollutant]

    return calculate_rolling_average(
        records=records,
        window_hours=config["window"],
        min_valid_hours=config["minimum"],
        as_of=as_of
    )
