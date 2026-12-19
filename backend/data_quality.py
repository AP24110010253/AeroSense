
from datetime import datetime, timezone


def audit_hourly_records(records):
    """
    Audit OpenAQ hourly records.

    Returns coverage statistics and accepted/rejected records.
    Does not calculate AQI.
    """

    accepted = []
    rejected = []

    for record in records:

        value = record.get("value")
        coverage = record.get("coverage") or {}
        period = record.get("period") or {}

        percentage = coverage.get("percentCoverage", 0)
        observed = coverage.get("observedCount", 0)
        expected = coverage.get("expectedCount", 0)

        timestamp = (
            period.get("datetimeTo", {}).get("utc")
        )

        if value is None:
            rejected.append({
                "timestamp": timestamp,
                "reason": "Missing measurement"
            })
            continue

        if percentage < 75:
            rejected.append({
                "timestamp": timestamp,
                "reason": "Coverage below 75%"
            })
            continue

        if observed <= 0 or expected <= 0:
            rejected.append({
                "timestamp": timestamp,
                "reason": "Invalid observation count"
            })
            continue

        if observed / expected < 0.75:
            rejected.append({
                "timestamp": timestamp,
                "reason": "Insufficient observation coverage"
            })
            continue

        accepted.append({
            "timestamp": timestamp,
            "value": value,
            "coverage": percentage
        })

    return {
        "total_records": len(records),
        "accepted_records": len(accepted),
        "rejected_records": len(rejected),
        "accepted": accepted,
        "rejected": rejected
    }
