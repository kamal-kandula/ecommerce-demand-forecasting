"""Simple moving-average demand baseline from daily SKU sales observations."""
from __future__ import annotations

import math
from collections import defaultdict
from datetime import date
from typing import Any


def validate_records(records: Any) -> list[str]:
    if not isinstance(records, list):
        return ["records must be a list"]
    errors: list[str] = []
    for index, row in enumerate(records):
        if not isinstance(row, dict):
            errors.append(f"record[{index}] must be an object")
            continue
        if not isinstance(row.get("sku"), str) or not row["sku"].strip():
            errors.append(f"record[{index}].sku must be non-empty text")
        try:
            date.fromisoformat(str(row.get("date", "")))
        except ValueError:
            errors.append(f"record[{index}].date must be YYYY-MM-DD")
        try:
            quantity = float(row.get("units_sold"))
        except (TypeError, ValueError):
            errors.append(f"record[{index}].units_sold must be numeric")
            continue
        if not math.isfinite(quantity) or quantity < 0:
            errors.append(f"record[{index}].units_sold must be finite and non-negative")
    return errors


def analyze(records: list[dict[str, Any]], window: int = 3) -> list[dict[str, Any]]:
    errors = validate_records(records)
    if errors:
        raise ValueError("; ".join(errors))
    if not isinstance(window, int) or isinstance(window, bool) or window < 1:
        raise ValueError("window must be a positive integer")

    series: dict[str, dict[str, float]] = defaultdict(dict)
    for row in records:
        sku, day = row["sku"], row["date"]
        series[sku][day] = series[sku].get(day, 0.0) + float(row["units_sold"])

    output = []
    for sku, daily_values in sorted(series.items()):
        ordered = sorted(daily_values.items())
        recent = [value for _, value in ordered[-window:]]
        average = sum(recent) / len(recent)
        output.append({
            "sku": sku,
            "observations": len(ordered),
            "recent_daily_average": round(average, 3),
            "next_period_baseline": round(average, 3),
            "window_used": len(recent),
        })
    return output
