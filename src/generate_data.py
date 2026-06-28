"""Scenario: Reef Beverages — an Australian beverage distributor planning stock
across SKUs ahead of the summer peak (Dec-Feb in AU). Generates per-SKU daily
demand + supplier metadata. All costs in AUD."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

# sku, base daily demand, summer-peak multiplier, supplier lead time (days), unit cost AUD, current stock
SKUS = [
    ("SPK-WATER", 220, 1.8, 7,  0.85, 4200),
    ("COLA-330",  340, 1.5, 10, 0.70, 5200),
    ("GINGER-BR", 120, 1.4, 14, 1.10, 1800),
    ("ICED-COF",  180, 1.2, 9,  1.40, 2600),
    ("LEMONADE",  150, 2.0, 7,  0.90, 1500),
    ("ENERGY-X",  200, 1.3, 12, 1.60, 3800),
]


def _summer_factor(day_of_year: np.ndarray, peak: float) -> np.ndarray:
    # peak around mid-January (~day 15), trough mid-winter (~day 195)
    return 1 + (peak - 1) * np.cos(2 * np.pi * (day_of_year - 15) / 365)


def main(days: int = 540, seed: int = 11) -> None:
    rng = np.random.default_rng(seed)
    DATA.mkdir(parents=True, exist_ok=True)
    dates = pd.date_range("2024-07-01", periods=days, freq="D")
    doy = dates.dayofyear.to_numpy()

    rows = []
    for sku, base, peak, _lt, _cost, _stk in SKUS:
        trend = 1 + 0.0003 * np.arange(days)
        weekly = 1 + 0.12 * np.sin(2 * np.pi * np.arange(days) / 7)
        seasonal = _summer_factor(doy, peak)
        noise = rng.normal(1, 0.08, days)
        demand = np.clip(base * trend * weekly * seasonal * noise, 0, None).round(0)
        for d, q in zip(dates.strftime("%Y-%m-%d"), demand):
            rows.append((d, sku, int(q)))

    pd.DataFrame(rows, columns=["date", "sku", "units"]).to_csv(
        DATA / "demand.csv", index=False)
    pd.DataFrame([(s, lt, c, stk) for s, _, _, lt, c, stk in SKUS],
                 columns=["sku", "lead_time_days", "unit_cost_aud", "current_stock"]
                 ).to_csv(DATA / "sku_meta.csv", index=False)
    print(f"Generated {days} days x {len(SKUS)} SKUs of demand -> {DATA}")


if __name__ == "__main__":
    main()
