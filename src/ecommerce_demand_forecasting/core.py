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
        date_value = row.get("date")
        try:
            parsed_date = date.fromisoformat(str(date_value))
            if parsed_date.isoformat() != date_value:
                raise ValueError
        except (TypeError, ValueError):
            errors.append(f"record[{index}].date must be YYYY-MM-DD")
        if isinstance(row.get("units_sold"), bool):
            errors.append(f"record[{index}].units_sold must be numeric, not boolean")
            continue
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


def backtest(
    records: list[dict[str, Any]], window: int = 3, min_history: int = 2
) -> dict[str, Any]:
    """Evaluate the moving-average baseline with expanding-origin one-step forecasts."""
    errors = validate_records(records)
    if errors:
        raise ValueError("; ".join(errors))
    if not isinstance(window, int) or isinstance(window, bool) or window < 1:
        raise ValueError("window must be a positive integer")
    if not isinstance(min_history, int) or isinstance(min_history, bool) or min_history < 1:
        raise ValueError("min_history must be a positive integer")

    series: dict[str, dict[str, float]] = defaultdict(dict)
    for row in records:
        sku, day = row["sku"], row["date"]
        series[sku][day] = series[sku].get(day, 0.0) + float(row["units_sold"])

    predictions = []
    absolute_errors = []
    squared_errors = []
    absolute_actuals = []
    for sku, daily_values in sorted(series.items()):
        ordered = sorted(daily_values.items())
        for index in range(min_history, len(ordered)):
            history = [value for _, value in ordered[max(0, index - window):index]]
            actual_day, actual = ordered[index]
            forecast = sum(history) / len(history)
            error = forecast - actual
            predictions.append({
                "sku": sku, "date": actual_day,
                "actual": round(actual, 3), "forecast": round(forecast, 3),
                "absolute_error": round(abs(error), 3),
            })
            absolute_errors.append(abs(error))
            squared_errors.append(error * error)
            absolute_actuals.append(abs(actual))

    if not predictions:
        return {"status": "insufficient_history", "evaluated_points": 0, "metrics": None, "predictions": []}
    mae = sum(absolute_errors) / len(absolute_errors)
    rmse = math.sqrt(sum(squared_errors) / len(squared_errors))
    denominator = sum(absolute_actuals)
    wape = sum(absolute_errors) / denominator if denominator else None
    return {
        "status": "evaluated",
        "evaluated_points": len(predictions),
        "metrics": {
            "mae": round(mae, 4),
            "rmse": round(rmse, 4),
            "wape": round(wape, 4) if wape is not None else None,
        },
        "predictions": predictions,
        "method": "rolling-origin one-step-ahead trailing moving average",
    }
