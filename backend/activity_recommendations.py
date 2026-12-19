
"""
AeroSense - Explainable Outdoor Activity Intelligence.

This is a rule-based decision-support feature, not a medical
diagnosis or a guarantee that outdoor air is safe.
"""

from datetime import datetime, timezone


FRESHNESS_LIMIT_HOURS = 2

ACTIVITIES = {
    "walking": {
        "name": "Walking",
        "intensity": "Light to moderate",
    },
    "cricket": {
        "name": "Outdoor Cricket",
        "intensity": "Moderate to strenuous",
    },
    "running": {
        "name": "Running",
        "intensity": "Strenuous",
    },
}


def parse_timestamp(value):
    """Parse an ISO timestamp and normalize it to UTC."""

    if not value:
        return None

    try:
        timestamp = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        if timestamp.tzinfo is None:
            return None

        return timestamp.astimezone(timezone.utc)

    except (ValueError, TypeError, AttributeError):
        return None


def check_data_freshness(calculation_time, now=None):
    """Check whether the AQI calculation is recent enough."""

    timestamp = parse_timestamp(calculation_time)

    if timestamp is None:
        return {
            "status": "Unknown",
            "age_hours": None,
            "message": "Calculation timestamp is missing or invalid.",
        }

    if now is None:
        now = datetime.now(timezone.utc)

    if now.tzinfo is None:
        raise ValueError("Current time must include timezone information.")

    age_hours = (
        now.astimezone(timezone.utc) - timestamp
    ).total_seconds() / 3600

    if age_hours < 0:
        return {
            "status": "Invalid",
            "age_hours": round(age_hours, 2),
            "message": "Calculation timestamp is in the future.",
        }

    if age_hours > FRESHNESS_LIMIT_HOURS:
        return {
            "status": "Stale",
            "age_hours": round(age_hours, 2),
            "message": "AQI data is too old for an activity recommendation.",
        }

    return {
        "status": "Fresh",
        "age_hours": round(age_hours, 2),
        "message": "AQI data is recent.",
    }


def get_activity_decision(aqi, activity, vulnerable=False):
    """Generate an activity decision based on AQI and intensity."""

    strenuous = activity in ("cricket", "running")

    if aqi <= 50:
        return {
            "decision": "Suitable",
            "level": "Low concern",
            "advice": "Normal outdoor activity can continue.",
        }

    if aqi <= 100:
        if vulnerable and strenuous:
            return {
                "decision": "Use caution",
                "level": "Sensitive-group caution",
                "advice": (
                    "Sensitive individuals should reduce prolonged "
                    "or strenuous outdoor exertion."
                ),
            }

        return {
            "decision": "Suitable with awareness",
            "level": "Some caution",
            "advice": "Monitor conditions and how you feel.",
        }

    if aqi <= 200:
        if vulnerable:
            return {
                "decision": "Avoid strenuous activity",
                "level": "Elevated concern",
                "advice": (
                    "Avoid prolonged or strenuous outdoor exertion. "
                    "Consider a lighter indoor alternative."
                ),
            }

        if strenuous:
            return {
                "decision": "Reduce intensity",
                "level": "Elevated concern",
                "advice": (
                    "Reduce duration and intensity. Avoid prolonged "
                    "strenuous outdoor exertion."
                ),
            }

        return {
            "decision": "Proceed with caution",
            "level": "Elevated concern",
            "advice": (
                "Keep activity light, avoid prolonged exertion, "
                "and monitor symptoms."
            ),
        }

    if aqi <= 300:
        return {
            "decision": "Avoid outdoor exertion",
            "level": "High concern",
            "advice": (
                "Avoid outdoor physical exertion. "
                "Choose an indoor alternative."
            ),
        }

    if aqi <= 400:
        return {
            "decision": "Avoid outdoor activity",
            "level": "Very high concern",
            "advice": (
                "Avoid outdoor physical activities and reduce exposure."
            ),
        }

    return {
        "decision": "Stay indoors",
        "level": "Severe concern",
        "advice": (
            "Avoid outdoor physical activity and follow official "
            "local health advisories."
        ),
    }


def generate_activity_recommendations(
    aqi_result,
    pollutant_details,
    calculation_time,
    now=None,
):
    """
    Generate explainable activity recommendations.

    Requires a successfully calculated AQI and fresh data.
    """

    if not isinstance(aqi_result, dict):
        raise ValueError("Invalid AQI result.")

    if not isinstance(pollutant_details, dict):
        raise ValueError("Invalid pollutant details.")

    freshness = check_data_freshness(
        calculation_time,
        now=now
    )

    aqi = aqi_result.get("aqi")

    if (
        aqi_result.get("status") != "Calculated"
        or not isinstance(aqi, int)
        or isinstance(aqi, bool)
        or not 0 <= aqi <= 500
    ):
        return {
            "status": "Unavailable",
            "message": "A valid overall AQI is not available.",
            "data_freshness": freshness,
            "activities": {},
        }

    if freshness["status"] != "Fresh":
        return {
            "status": "Unavailable",
            "message": freshness["message"],
            "data_freshness": freshness,
            "activities": {},
        }

    dominant = aqi_result.get("dominant_pollutant")
    dominant_data = pollutant_details.get(dominant, {})

    dominant_average = dominant_data.get("average")
    dominant_unit = dominant_data.get("unit", "")

    explanation = (
        f"{dominant} is the dominant pollutant, "
        f"with the highest sub-index."
    )

    if dominant_average is not None:
        explanation += (
            f" Its rolling average is "
            f"{dominant_average} {dominant_unit}."
        )

    recommendations = {}

    for activity, details in ACTIVITIES.items():

        general = get_activity_decision(aqi, activity)
        sensitive = get_activity_decision(
            aqi,
            activity,
            vulnerable=True
        )

        recommendations[activity] = {
            "name": details["name"],
            "intensity": details["intensity"],
            "general_population": general,
            "sensitive_groups": sensitive,
            "reason": explanation,
        }

    return {
        "status": "Generated",
        "aqi": aqi,
        "category": aqi_result.get("category"),
        "dominant_pollutant": dominant,
        "data_freshness": freshness,
        "recommendation_type": "Rule-based decision support",
        "activities": recommendations,
        "disclaimer": (
            "Recommendations are general decision support, "
            "not medical advice or a guarantee of safety. "
            "Follow official local health advisories."
        ),
    }
