from __future__ import annotations
from collections import defaultdict
from typing import Any

def validate_records(records: list[dict[str,Any]]) -> list[str]:
    if not isinstance(records,list): return ["records must be a list"]
    return [f"record[{i}] must be an object" for i,r in enumerate(records) if not isinstance(r,dict)]
def analyze(records: list[dict[str,Any]], window: int=3) -> list[dict[str,Any]]:
    if window<1: raise ValueError("window must be positive")
    series=defaultdict(dict)
    for r in records:
        sku=r.get("sku"); day=str(r.get("date",""))
        if not sku or not day: continue
        qty=float(r.get("units_sold",0))
        if qty<0: raise ValueError(f"negative units_sold for {sku} on {day}")
        series[sku][day]=series[sku].get(day,0)+qty
    output=[]
    for sku, days in sorted(series.items()):
        ordered=sorted(days.items()); recent=[v for _,v in ordered[-window:]]
        avg=sum(recent)/len(recent); output.append({"sku":sku,"observations":len(ordered),"recent_daily_average":round(avg,3),"next_period_baseline":round(avg,3),"window_used":len(recent)})
    return output

