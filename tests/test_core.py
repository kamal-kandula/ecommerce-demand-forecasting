import pytest

from ecommerce_demand_forecasting import core


def test_forecast_baseline_uses_latest_window_and_aggregates_duplicate_days():
    rows = [
        {"sku": "A", "date": "2026-01-01", "units_sold": 2},
        {"sku": "A", "date": "2026-01-02", "units_sold": 4},
        {"sku": "A", "date": "2026-01-02", "units_sold": 2},
        {"sku": "A", "date": "2026-01-03", "units_sold": 6},
        {"sku": "A", "date": "2026-01-04", "units_sold": 10},
    ]
    result = core.analyze(rows, window=2)[0]
    assert result["observations"] == 4
    assert result["recent_daily_average"] == 8.0
    assert result["window_used"] == 2


@pytest.mark.parametrize("quantity", [-1, float("nan"), float("inf"), "many"])
def test_invalid_units_are_rejected(quantity):
    assert core.validate_records([{"sku": "A", "date": "2026-01-01", "units_sold": quantity}])


def test_invalid_date_and_sku_are_rejected():
    assert core.validate_records([{"sku": "", "date": "yesterday", "units_sold": 2}])


def test_window_must_be_positive_integer():
    with pytest.raises(ValueError):
        core.analyze([], window=0)
    with pytest.raises(ValueError):
        core.analyze([], window=1.5)


def test_empty_input():
    assert core.analyze([]) == []


def test_rolling_origin_backtest_reports_error_metrics():
    rows = [
        {"sku": "A", "date": "2026-01-01", "units_sold": 2},
        {"sku": "A", "date": "2026-01-02", "units_sold": 4},
        {"sku": "A", "date": "2026-01-03", "units_sold": 6},
        {"sku": "A", "date": "2026-01-04", "units_sold": 8},
    ]
    result = core.backtest(rows, window=2, min_history=2)
    assert result["status"] == "evaluated"
    assert result["evaluated_points"] == 2
    assert result["metrics"]["mae"] == 3.0
    assert result["metrics"]["rmse"] > 0
    assert result["predictions"][0]["forecast"] == 3.0


def test_backtest_returns_insufficient_history_for_short_series():
    rows = [{"sku": "A", "date": "2026-01-01", "units_sold": 2}]
    assert core.backtest(rows)["status"] == "insufficient_history"


@pytest.mark.parametrize("day", ["20260101", "2026-1-01", "2026-02-30"])
def test_date_must_use_real_calendar_iso_format(day):
    assert core.validate_records([{"sku": "A", "date": day, "units_sold": 1}])


def test_boolean_units_are_not_accepted_as_numeric_demand():
    assert core.validate_records([{"sku": "A", "date": "2026-01-01", "units_sold": True}])
