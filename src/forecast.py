"""Forecast demand with confidence intervals and flag supply-risk days.
Run after generate_data:  python src/forecast.py"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
HORIZON = 30

try:
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    HAVE_SM = True
except Exception:
    HAVE_SM = False


def main() -> None:
    s = pd.read_csv(DATA / "demand.csv", parse_dates=["date"]).set_index("date")["demand"]

    if HAVE_SM:
        fit = ExponentialSmoothing(s, trend="add", seasonal="add",
                                   seasonal_periods=7).fit()
        fc = fit.forecast(HORIZON)
        sigma = (s - fit.fittedvalues).std()
    else:
        level = s.ewm(span=14).mean().iloc[-1]
        seasonal = s.groupby(s.index.dayofweek).mean() - s.mean()
        idx = pd.date_range(s.index[-1] + pd.Timedelta(days=1), periods=HORIZON)
        fc = pd.Series([level + seasonal[d.dayofweek] for d in idx], index=idx)
        sigma = s.diff().std()

    lower = (fc - 1.96 * sigma).round(1)
    upper = (fc + 1.96 * sigma).round(1)
    safety = float(s.tail(30).mean() * 0.6)              # reorder / safety-stock line

    out = pd.DataFrame({
        "date": fc.index.strftime("%Y-%m-%d"),
        "forecast": fc.round(1).values,
        "lower_95": lower.values,
        "upper_95": upper.values,
    })
    out["supply_risk"] = np.where(out["lower_95"] < safety, "RISK", "ok")
    out.to_csv(ROOT / "forecast.csv", index=False)

    print(f"Engine: {'Holt-Winters (statsmodels)' if HAVE_SM else 'EWMA + seasonal fallback'}")
    print(out.head(14).to_string(index=False))
    print(f"\nSafety threshold: {safety:.1f} | "
          f"Risk days flagged: {(out['supply_risk'] == 'RISK').sum()} / {HORIZON}")
    print("Wrote forecast.csv")


if __name__ == "__main__":
    main()
