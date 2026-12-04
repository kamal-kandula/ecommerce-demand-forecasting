from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from . import core

app = FastAPI(
    title="E-Commerce Sales Analytics & Demand Forecasting",
    version="1.1.0",
    description="SKU-level moving-average baseline with rolling-origin backtesting.",
)


class AnalyzeRequest(BaseModel):
    records: list[dict[str, Any]]
    window: int = Field(default=3, ge=1, le=90)


class BacktestRequest(BaseModel):
    records: list[dict[str, Any]]
    window: int = Field(default=3, ge=1, le=90)
    min_history: int = Field(default=2, ge=1, le=365)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ecommerce_demand_forecasting"}


@app.post("/analyze")
def analyze(payload: AnalyzeRequest):
    errors = core.validate_records(payload.records)
    if errors:
        raise HTTPException(status_code=422, detail=errors)
    try:
        return {"result": core.analyze(payload.records, window=payload.window)}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/backtest")
def run_backtest(payload: BacktestRequest):
    errors = core.validate_records(payload.records)
    if errors:
        raise HTTPException(status_code=422, detail=errors)
    try:
        return core.backtest(payload.records, window=payload.window, min_history=payload.min_history)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
