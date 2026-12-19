
"""
AeroSense - Pollutant unit conversion utilities.
"""

import math


def convert_concentration(value, from_unit, to_unit):
    """Convert pollutant concentration units."""

    if (
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or not math.isfinite(value)
        or value < 0
    ):
        raise ValueError("Value must be finite, numeric and non-negative.")

    conversions = {
        ("µg/m³", "mg/m³"): 0.001,
        ("mg/m³", "µg/m³"): 1000,
    }

    if from_unit == to_unit:
        return value

    conversion = conversions.get((from_unit, to_unit))

    if conversion is None:
        raise ValueError(
            f"Unsupported conversion: {from_unit} to {to_unit}"
        )

    return round(value * conversion, 6)


def normalize_aqi_measurement(pollutant, value, unit):
    """Normalize a concentration to the AQI engine's expected unit."""

    expected_units = {
        "PM2.5": "µg/m³",
        "PM10": "µg/m³",
        "NO2": "µg/m³",
        "SO2": "µg/m³",
        "NH3": "µg/m³",
        "O3": "µg/m³",
        "CO": "mg/m³",
    }

    if pollutant not in expected_units:
        raise ValueError(f"Unsupported pollutant: {pollutant}")

    expected_unit = expected_units[pollutant]

    return {
        "value": convert_concentration(
            value,
            unit,
            expected_unit
        ),
        "unit": expected_unit
    }
