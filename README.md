# Demand-Variability & Supply-Risk Forecasting

> Forecasts demand **with confidence intervals** and flags supply-risk days early — shifting operations from reactive to predictive and cutting holding-cost and stockout/SLA-breach exposure.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Time Series](https://img.shields.io/badge/Time%20Series-forecasting-0D9488)
![License](https://img.shields.io/badge/license-MIT-green)

---

## The Problem
Without early-warning systems, operations teams stay **reactive** — driving up holding costs, stockout risk, and SLA breaches. Every day of forecast lead time is inventory you don't over-order and a stockout you pre-empt.

## The Architecture
- **Trend + weekly/monthly seasonality** demand series.
- **Holt-Winters** forecasting via statsmodels — with an automatic **EWMA + seasonal fallback** so it runs without statsmodels.
- **95% confidence intervals** quantify uncertainty instead of hiding it.
- **Supply-risk flags** when the lower bound breaches a safety-stock threshold.

## The Result
Outputs a 30-day `forecast.csv` with `forecast / lower_95 / upper_95 / supply_risk` per day — actionable lead time for planners.

## Quickstart
```bash
python -m venv .venv && source .venv/Scripts/activate
pip install -r requirements.txt
python src/generate_data.py    # synthetic daily demand
python src/forecast.py         # -> forecast.csv (forecast + CIs + risk flags)
```

## Sample Output
```
Engine: EWMA + seasonal fallback
      date  forecast  lower_95  upper_95 supply_risk
2025-12-23      80.9      62.9      98.9          ok
Safety threshold: 45.7 | Risk days flagged: 0 / 30
```
> Install `statsmodels` (uncomment in requirements.txt) to switch to Holt-Winters automatically.

## Structure
```
src/generate_data.py  # synthetic demand series (swap for your real history)
src/forecast.py       # decomposition + forecast + CIs + risk flags
```

## License
MIT — © 2026 Gaurav Warke
