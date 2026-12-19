
from datetime import datetime, timezone


# --------------------------------------------------
# RELIABILITY CONFIGURATION
# --------------------------------------------------

FRESHNESS_LIMIT_HOURS = 2

EXPECTED_POLLUTANTS = [
    "CO",
    "NO2",
    "O3",
    "PM10",
    "PM2.5",
    "SO2",
]

MINIMUM_RELIABILITY_SCORE = 70


# --------------------------------------------------
# TIMESTAMP UTILITIES
# --------------------------------------------------

def parse_timestamp(timestamp):
    """Parse an ISO timestamp and normalize it to UTC."""

    if isinstance(timestamp, datetime):
        parsed = timestamp

    elif isinstance(timestamp, str):
        try:
            parsed = datetime.fromisoformat(
                timestamp.replace("Z", "+00:00")
            )
        except ValueError:
            return None

    else:
        return None

    if parsed.tzinfo is None:
        return None

    return parsed.astimezone(timezone.utc)


# --------------------------------------------------
# DATA FRESHNESS
# --------------------------------------------------

def calculate_freshness(timestamp, now=None):
    """Evaluate how recently a measurement was recorded."""

    recorded_at = parse_timestamp(timestamp)

    if recorded_at is None:
        return {
            "status": "Unknown",
            "age_hours": None,
            "message": "Measurement timestamp is missing or invalid."
        }

    current_time = now or datetime.now(timezone.utc)

    if current_time.tzinfo is None:
        raise ValueError("Current time must be timezone-aware.")

    current_time = current_time.astimezone(timezone.utc)

    age_seconds = (current_time - recorded_at).total_seconds()

    if age_seconds < 0:
        return {
            "status": "Invalid",
            "age_hours": round(age_seconds / 3600, 2),
            "message": "Measurement timestamp is in the future."
        }

    age_hours = round(age_seconds / 3600, 2)

    if age_hours <= FRESHNESS_LIMIT_HOURS:
        status = "Fresh"
        message = "Measurement is within the freshness limit."

    else:
        status = "Stale"
        message = "Measurement is older than the freshness limit."

    return {
        "status": status,
        "age_hours": age_hours,
        "message": message
    }


# --------------------------------------------------
# POLLUTANT COMPLETENESS
# --------------------------------------------------

def calculate_completeness(pollutant_details):
    """Measure availability of expected pollutant averages."""

    available = []
    unavailable = []

    for pollutant in EXPECTED_POLLUTANTS:

        details = pollutant_details.get(pollutant, {})

        value = details.get("average")
        status = details.get("status")

        if (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and status == "Average calculated"
        ):
            available.append(pollutant)

        else:
            unavailable.append(pollutant)

    total = len(EXPECTED_POLLUTANTS)

    score = (
        len(available) / total * 100
        if total else 0
    )

    return {
        "expected_pollutants": total,
        "available_pollutants": len(available),
        "unavailable_pollutants": unavailable,
        "available_pollutant_names": available,
        "completeness_percentage": round(score, 2)
    }


# --------------------------------------------------
# HOURLY DATA COVERAGE
# --------------------------------------------------

def calculate_hourly_coverage(pollutant_details):
    """Evaluate valid-hour coverage for each pollutant."""

    coverage = {}

    for pollutant in EXPECTED_POLLUTANTS:

        details = pollutant_details.get(pollutant, {})

        valid_hours = details.get("valid_hours", 0)
        window_hours = details.get("window_hours", 0)

        if (
            not isinstance(valid_hours, (int, float))
            or isinstance(valid_hours, bool)
            or not isinstance(window_hours, (int, float))
            or isinstance(window_hours, bool)
            or window_hours <= 0
            or valid_hours < 0
        ):
            percentage = None

        else:
            percentage = round(
                min(valid_hours, window_hours) / window_hours * 100,
                2
            )

        coverage[pollutant] = {
            "valid_hours": valid_hours,
            "window_hours": window_hours,
            "coverage_percentage": percentage
        }

    valid_percentages = [
        item["coverage_percentage"]
        for item in coverage.values()
        if item["coverage_percentage"] is not None
    ]

    average_coverage = (
        round(sum(valid_percentages) / len(valid_percentages), 2)
        if valid_percentages else 0
    )

    return {
        "pollutant_coverage": coverage,
        "average_coverage_percentage": average_coverage
    }


# --------------------------------------------------
# OVERALL RELIABILITY
# --------------------------------------------------

def calculate_reliability(
    calculation_time,
    pollutant_details,
    now=None
):
    """Generate a transparent station reliability assessment."""

    freshness = calculate_freshness(
        calculation_time,
        now=now
    )

    completeness = calculate_completeness(
        pollutant_details
    )

    hourly_coverage = calculate_hourly_coverage(
        pollutant_details
    )

    # Weighted engineering score, not an official AQI standard.
    freshness_score = (
        100 if freshness["status"] == "Fresh" else 0
    )

    completeness_score = completeness[
        "completeness_percentage"
    ]

    coverage_score = hourly_coverage[
        "average_coverage_percentage"
    ]

    reliability_score = round(
        0.30 * freshness_score
        + 0.30 * completeness_score
        + 0.40 * coverage_score,
        2
    )

    if freshness["status"] != "Fresh":
        status = "Stale or unavailable"

    elif completeness_score < 50:
        status = "Insufficient data"

    elif reliability_score >= MINIMUM_RELIABILITY_SCORE:
        status = "High"

    else:
        status = "Moderate"

    return {
        "status": status,
        "reliability_score": reliability_score,
        "score_type": "Provisional engineering score",
        "freshness": freshness,
        "completeness": completeness,
        "hourly_coverage": hourly_coverage,
        "methodology_note": (
            "This score is an internal data-quality indicator, "
            "not an official CPCB metric or a guarantee of "
            "measurement accuracy."
        )
    }
