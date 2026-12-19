
"""
AeroSense - CPCB National AQI calculation engine.

Inputs must be validated, time-averaged concentrations.
This module does not calculate AQI from instantaneous readings.

Minimum valid-hour thresholds are configurable implementation
choices and should be verified against the official CPCB protocol.
"""

import math


AQI_CATEGORIES = [
    (0, 50, "Good"),
    (51, 100, "Satisfactory"),
    (101, 200, "Moderate"),
    (201, 300, "Poor"),
    (301, 400, "Very Poor"),
    (401, 500, "Severe"),
]

AQI_BREAKPOINTS = [0, 50, 100, 200, 300, 400]

POLLUTANT_BREAKPOINTS = {
    "PM2.5": [0, 30, 60, 90, 120, 250],
    "PM10":  [0, 50, 100, 250, 350, 430],
    "NO2":   [0, 40, 80, 180, 280, 400],
    "SO2":   [0, 40, 80, 380, 800, 1600],
    "NH3":   [0, 200, 400, 800, 1200, 1800],
    "O3":    [0, 50, 100, 168, 208, 748],
    "CO":    [0, 1, 2, 10, 17, 34],
}

EXPECTED_UNITS = {
    "PM2.5": "µg/m³",
    "PM10": "µg/m³",
    "NO2": "µg/m³",
    "SO2": "µg/m³",
    "NH3": "µg/m³",
    "O3": "µg/m³",
    "CO": "mg/m³",
}

AVERAGING_PERIODS = {
    "PM2.5": 24,
    "PM10": 24,
    "NO2": 24,
    "SO2": 24,
    "NH3": 24,
    "O3": 8,
    "CO": 8,
}

# Provisional implementation thresholds.
# These are not asserted to be official CPCB eligibility rules.
MINIMUM_VALID_HOURS = {
    "PM2.5": 16,
    "PM10": 16,
    "NO2": 16,
    "SO2": 16,
    "NH3": 16,
    "O3": 6,
    "CO": 6,
}


def is_valid_number(value):
    """Check for a finite numeric value, excluding booleans."""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def get_aqi_category(value):
    """Return the configured AQI category."""

    if not is_valid_number(value) or value < 0:
        return "Invalid"

    for lower, upper, category in AQI_CATEGORIES:
        if lower <= value <= upper:
            return category

    return "Severe" if value > 500 else "Invalid"


def calculate_sub_index(pollutant, concentration):
    """
    Calculate a pollutant sub-index using linear interpolation.

    CO must be supplied in mg/m³.
    Other pollutants must be supplied in µg/m³.
    """

    if pollutant not in POLLUTANT_BREAKPOINTS:
        raise ValueError(f"Unsupported pollutant: {pollutant}")

    if not is_valid_number(concentration) or concentration < 0:
        raise ValueError(
            "Concentration must be finite and non-negative."
        )

    breakpoints = POLLUTANT_BREAKPOINTS[pollutant]

    if concentration > breakpoints[-1]:
        return 500

    for index in range(len(breakpoints) - 1):
        concentration_low = breakpoints[index]
        concentration_high = breakpoints[index + 1]

        if concentration <= concentration_high:
            index_low = AQI_BREAKPOINTS[index]
            index_high = AQI_BREAKPOINTS[index + 1]

            sub_index = (
                (index_high - index_low)
                / (concentration_high - concentration_low)
            ) * (
                concentration - concentration_low
            ) + index_low

            return round(sub_index)

    return 500


def calculate_cpcb_aqi(averaged_measurements):
    """
    Calculate overall AQI from validated pollutant averages.

    Expected input:

    {
        "PM2.5": {
            "value": 30,
            "unit": "µg/m³",
            "averaging_hours": 24,
            "valid_hours": 16
        }
    }

    Each pollutant must have its configured averaging period,
    minimum valid hours, and expected concentration unit.

    Overall AQI requires at least three valid pollutants,
    including PM2.5 or PM10.
    """

    if not isinstance(averaged_measurements, dict):
        raise ValueError("Measurements must be supplied as a dictionary.")

    sub_indices = {}
    rejected = {}

    for pollutant, reading in averaged_measurements.items():

        if pollutant not in AVERAGING_PERIODS:
            rejected[pollutant] = "Unsupported pollutant."
            continue

        if not isinstance(reading, dict):
            rejected[pollutant] = "Invalid measurement format."
            continue

        expected_period = AVERAGING_PERIODS[pollutant]
        required_hours = MINIMUM_VALID_HOURS[pollutant]

        if reading.get("averaging_hours") != expected_period:
            rejected[pollutant] = (
                f"Requires a {expected_period}-hour average."
            )
            continue

        if reading.get("unit") != EXPECTED_UNITS[pollutant]:
            rejected[pollutant] = "Incorrect concentration unit."
            continue

        valid_hours = reading.get("valid_hours", 0)

        if (
            not isinstance(valid_hours, int)
            or isinstance(valid_hours, bool)
            or valid_hours < required_hours
        ):
            rejected[pollutant] = (
                f"Requires at least {required_hours} valid hours."
            )
            continue

        concentration = reading.get("value")

        try:
            sub_indices[pollutant] = calculate_sub_index(
                pollutant,
                concentration
            )
        except (ValueError, TypeError):
            rejected[pollutant] = "Invalid concentration value."

    has_particulate = (
        "PM2.5" in sub_indices or "PM10" in sub_indices
    )

    if len(sub_indices) < 3 or not has_particulate:
        return {
            "aqi": None,
            "category": None,
            "status": "Insufficient data",
            "message": (
                "At least three valid pollutant sub-indices "
                "including PM2.5 or PM10 are required."
            ),
            "sub_indices": sub_indices,
            "rejected_measurements": rejected,
        }

    dominant_pollutant = max(
        sub_indices,
        key=sub_indices.get
    )

    overall_aqi = sub_indices[dominant_pollutant]

    return {
        "aqi": overall_aqi,
        "category": get_aqi_category(overall_aqi),
        "status": "Calculated",
        "dominant_pollutant": dominant_pollutant,
        "sub_indices": sub_indices,
        "rejected_measurements": rejected,
    }
