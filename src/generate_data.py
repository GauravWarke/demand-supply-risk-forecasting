"""Generate a synthetic daily demand series with trend + weekly/monthly
seasonality + noise."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def main(days: int = 540, seed: int = 11) -> None:
    rng = np.random.default_rng(seed)
    DATA.mkdir(parents=True, exist_ok=True)

    t = np.arange(days)
    trend = 50 + 0.05 * t
    seasonal = 10 * np.sin(2 * np.pi * t / 7) + 6 * np.sin(2 * np.pi * t / 30)
    noise = rng.normal(0, 5, days)
    demand = np.clip(trend + seasonal + noise, 0, None).round(1)

    dates = pd.date_range("2024-07-01", periods=days, freq="D").strftime("%Y-%m-%d")
    pd.DataFrame({"date": dates, "demand": demand}).to_csv(DATA / "demand.csv", index=False)
    print(f"Generated {days} days of demand -> {DATA}")


if __name__ == "__main__":
    main()
