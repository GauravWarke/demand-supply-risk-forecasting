"""Per-SKU demand forecast with confidence intervals, safety stock, reorder
points, and reorder recommendations for Reef Beverages. Run:  python src/forecast.py"""
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
HORIZON = 30
Z_95 = 1.65          # service level ~95%

try:
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    HAVE_SM = True
except Exception:
    HAVE_SM = False


def _forecast(series: pd.Series):
    if HAVE_SM:
        fit = ExponentialSmoothing(series, trend="add", seasonal="add",
                                   seasonal_periods=7).fit()
        fc = fit.forecast(HORIZON)
        sigma = (series - fit.fittedvalues).std()
    else:
        level = series.ewm(span=14).mean().iloc[-1]
        seasonal = series.groupby(series.index.dayofweek).mean() - series.mean()
        idx = pd.date_range(series.index[-1] + pd.Timedelta(days=1), periods=HORIZON)
        fc = pd.Series([level + seasonal[d.dayofweek] for d in idx], index=idx)
        sigma = series.diff().std()
    return fc, float(sigma)


def main() -> None:
    demand = pd.read_csv(DATA / "demand.csv", parse_dates=["date"])
    meta = pd.read_csv(DATA / "sku_meta.csv").set_index("sku")

    recs = []
    for sku, g in demand.groupby("sku"):
        s = g.set_index("date")["units"].astype(float)
        fc, sigma = _forecast(s)
        lead = int(meta.loc[sku, "lead_time_days"])
        cost = float(meta.loc[sku, "unit_cost_aud"])
        stock = int(meta.loc[sku, "current_stock"])

        avg_daily = float(fc.mean())
        demand_over_lead = avg_daily * lead
        safety_stock = Z_95 * sigma * math.sqrt(lead)
        reorder_point = round(demand_over_lead + safety_stock)
        order_units = max(0, round(reorder_point + avg_daily * HORIZON - stock))
        status = "REORDER" if stock < reorder_point else "ok"
        recs.append((sku, round(avg_daily), lead, round(safety_stock), reorder_point,
                     stock, status, order_units, round(order_units * cost, 2)))

    cols = ["sku", "avg_daily_forecast", "lead_time_days", "safety_stock",
            "reorder_point", "current_stock", "status", "recommended_order_units",
            "order_value_aud"]
    out = pd.DataFrame(recs, columns=cols).sort_values("order_value_aud", ascending=False)
    out.to_csv(ROOT / "reorder_recommendations.csv", index=False)

    print(f"Engine: {'Holt-Winters (statsmodels)' if HAVE_SM else 'EWMA + seasonal fallback'}")
    print(out.to_string(index=False))
    need = out[out["status"] == "REORDER"]
    print("\n================ SUPPLY PLAN (AUD) ================")
    print(f"SKUs needing reorder : {len(need)} of {len(out)}")
    print(f"Total order value    : ${out['order_value_aud'].sum():,.0f}")
    print("Recommendation: place POs for REORDER SKUs now to cover supplier lead "
          "time before the summer (Dec-Feb) demand peak.")
    print("Wrote reorder_recommendations.csv")


if __name__ == "__main__":
    main()
