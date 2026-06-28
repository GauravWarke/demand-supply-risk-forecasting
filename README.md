# Demand-Variability & Supply-Risk Forecasting

> **Scenario — Reef Beverages (Australian beverage distributor).**
> Forecasts **per-SKU** demand with confidence intervals ahead of the AU summer peak (Dec–Feb), then computes **safety stock + reorder points** and a costed **purchase-order plan (AUD)** — so planners reorder before stockouts, not after.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Time Series](https://img.shields.io/badge/Time%20Series-forecasting-0D9488)
![License](https://img.shields.io/badge/license-MIT-green)

---

## The Problem
Stockouts during the summer peak mean lost sales and SLA penalties; overstock ties up working capital. Reef needs forward demand per SKU and reorder triggers that respect supplier lead times.

## The Architecture
- **Per-SKU daily demand** with trend + weekly + AU-summer seasonality.
- **Holt-Winters** forecasting (statsmodels) with an automatic **EWMA + seasonal fallback**.
- **Inventory math**: `safety stock = z·σ·√lead_time`, `reorder point = demand-over-lead-time + safety stock`.
- Flags **REORDER** SKUs and sizes the recommended order + **order value in AUD**.

## The Result (sample run, synthetic AU data)
```
      sku  avg_daily_forecast  lead_time_days  reorder_point  current_stock  status  order_value_aud
 COLA-330                 560              10           5880           5200 REORDER          12236.0
 LEMONADE                 334               7           2457           1500 REORDER           9870.3
GINGER-BR                 192              14           2802           1800 REORDER           7452.5
SKUs needing reorder : 3 of 6 | Total order value: $63,158
```

## Quickstart
```bash
python -m venv .venv && source .venv/Scripts/activate
pip install -r requirements.txt
python src/generate_data.py    # per-SKU demand + supplier metadata
python src/forecast.py         # -> reorder_recommendations.csv
```
> Install `statsmodels` (uncomment in requirements.txt) to switch to Holt-Winters automatically.

## Structure
```
src/generate_data.py  # per-SKU demand + lead times + costs (swap for your real history)
src/forecast.py       # forecast + safety stock + reorder plan
```

## License
MIT — © 2026 Gaurav Warke
