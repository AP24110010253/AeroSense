
from data_quality import audit_hourly_records


records = [
    {
        "value": 45.0,
        "coverage": {
            "percentCoverage": 100,
            "observedCount": 4,
            "expectedCount": 4
        },
        "period": {
            "datetimeTo": {"utc": "2026-12-19T05:00:00Z"}
        }
    },
    {
        "value": 55.0,
        "coverage": {
            "percentCoverage": 75,
            "observedCount": 3,
            "expectedCount": 4
        },
        "period": {
            "datetimeTo": {"utc": "2026-12-19T06:00:00Z"}
        }
    },
    {
        "value": 65.0,
        "coverage": {
            "percentCoverage": 50,
            "observedCount": 2,
            "expectedCount": 4
        },
        "period": {
            "datetimeTo": {"utc": "2026-12-19T07:00:00Z"}
        }
    },
    {
        "value": None,
        "coverage": {
            "percentCoverage": 100,
            "observedCount": 4,
            "expectedCount": 4
        },
        "period": {
            "datetimeTo": {"utc": "2026-12-19T08:00:00Z"}
        }
    }
]

result = audit_hourly_records(records)

print("DATA QUALITY TEST RESULTS")
print(result)

assert result["total_records"] == 4
assert result["accepted_records"] == 2
assert result["rejected_records"] == 2

assert len(result["accepted"]) == 2
assert len(result["rejected"]) == 2

print("\nAll data-quality tests passed!")
