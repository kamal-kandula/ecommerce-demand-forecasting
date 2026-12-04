# E-Commerce Demand Forecasting

A SKU-level daily demand baseline using trailing moving averages, with rolling-origin backtesting and forecast error metrics.

## Implemented

- Validate SKU, date, and non-negative daily unit sales.
- Aggregate duplicate SKU/day rows before forecasting.
- Generate a configurable trailing moving-average baseline for each SKU.
- Evaluate the baseline with one-step-ahead rolling-origin forecasts.
- Report MAE, RMSE, and WAPE with per-period predictions.
- Expose forecast and backtest endpoints through FastAPI.

This project is a transparent statistical baseline, not a trained deep-learning or seasonal forecasting model. PySpark, Airflow, Redshift, and Instacart integrations are not implemented and are not claimed.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest -q
```

## Run the API

```bash
uvicorn ecommerce_demand_forecasting.api:app --reload
```

Open http://127.0.0.1:8000/docs.

### Forecast

POST /analyze accepts records with sku, date (YYYY-MM-DD), and units_sold, plus an optional window.

### Backtest

POST /backtest evaluates a one-step-ahead rolling-origin baseline. Example:

```json
{
  "records": [
    {"sku": "SKU-1", "date": "2026-01-01", "units_sold": 10},
    {"sku": "SKU-1", "date": "2026-01-02", "units_sold": 12},
    {"sku": "SKU-1", "date": "2026-01-03", "units_sold": 9},
    {"sku": "SKU-1", "date": "2026-01-04", "units_sold": 15}
  ],
  "window": 2,
  "min_history": 2
}
```

## Evaluation caveats

Backtesting is meaningful only with enough time-ordered observations and a holdout period that reflects the intended forecasting horizon. This baseline does not model promotions, holidays, stockouts, price changes, intermittent demand, or hierarchical product effects. WAPE is undefined when total actual demand is zero and is returned as null.

## License

MIT