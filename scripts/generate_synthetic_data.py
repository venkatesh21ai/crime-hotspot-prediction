from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass
class HotspotCenter:
    name: str
    lat: float
    lon: float
    spread: float
    weight: float


def generate_dataset(rows: int, seed: int, city: str) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    centers = [
        HotspotCenter("Downtown", 12.9716, 77.5946, 0.025, 1.0),
        HotspotCenter("Transit Hub", 12.9762, 77.6033, 0.015, 0.9),
        HotspotCenter("Market Belt", 12.9620, 77.5810, 0.020, 0.8),
        HotspotCenter("Industrial Edge", 12.9885, 77.6400, 0.030, 0.7),
    ]

    center_probs = np.array([c.weight for c in centers], dtype=float)
    center_probs /= center_probs.sum()

    chosen = rng.choice(len(centers), size=rows, p=center_probs)

    lats = np.empty(rows)
    lons = np.empty(rows)
    zones = []

    for i, idx in enumerate(chosen):
        c = centers[idx]
        lats[i] = rng.normal(c.lat, c.spread)
        lons[i] = rng.normal(c.lon, c.spread)
        zones.append(c.name)

    timestamps = pd.to_datetime("2022-01-01") + pd.to_timedelta(
        rng.integers(0, 365 * 24 * 60, size=rows), unit="m"
    )

    crime_types = np.array(
        ["Theft", "Burglary", "Assault", "Robbery", "Fraud", "Vandalism", "Cybercrime"]
    )
    crime_weights = np.array([0.24, 0.14, 0.18, 0.12, 0.10, 0.15, 0.07], dtype=float)
    crime_weights /= crime_weights.sum()
    ctype = rng.choice(crime_types, size=rows, p=crime_weights)

    weather = rng.choice(["Clear", "Cloudy", "Rainy", "Stormy"], size=rows, p=[0.42, 0.24, 0.27, 0.07])
    pop_density = rng.integers(2000, 32000, size=rows)

    hour = pd.Series(timestamps).dt.hour.to_numpy()
    dow = pd.Series(timestamps).dt.dayofweek.to_numpy()

    night_factor = np.where((hour >= 20) | (hour <= 4), 1.0, 0.35)
    weekend_factor = np.where(dow >= 5, 0.4, 0.0)
    weather_factor = np.select(
        [weather == "Stormy", weather == "Rainy", weather == "Cloudy"],
        [0.7, 0.45, 0.2],
        default=0.0,
    )
    type_factor_map = {
        "Robbery": 0.9,
        "Assault": 0.85,
        "Burglary": 0.7,
        "Theft": 0.55,
        "Vandalism": 0.45,
        "Fraud": 0.3,
        "Cybercrime": 0.25,
    }
    type_factor = np.array([type_factor_map[t] for t in ctype])

    geo_factor = np.zeros(rows)
    for c in centers:
        dist2 = ((lats - c.lat) ** 2 + (lons - c.lon) ** 2) / (c.spread**2)
        geo_factor += c.weight * np.exp(-0.5 * dist2)

    density_scaled = (pop_density - pop_density.min()) / (pop_density.max() - pop_density.min())

    risk = 0.22 + 0.42 * np.tanh(geo_factor / 2.0) + 0.20 * night_factor + 0.10 * weekend_factor
    risk += 0.18 * weather_factor + 0.20 * type_factor + 0.12 * density_scaled
    risk += rng.normal(0.0, 0.07, size=rows)
    risk = np.clip(risk, 0.02, 0.99)

    label = (risk >= 0.62).astype(int)

    severity = np.select(
        [risk >= 0.80, risk >= 0.62, risk >= 0.45],
        ["Critical", "High", "Medium"],
        default="Low",
    )

    return pd.DataFrame(
        {
            "city": city,
            "timestamp": timestamps,
            "latitude": lats.round(6),
            "longitude": lons.round(6),
            "zone": zones,
            "crime_type": ctype,
            "severity": severity,
            "weather": weather,
            "population_density": pop_density,
            "risk_score": risk.round(4),
            "hotspot_label": label,
        }
    ).sort_values("timestamp")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic crime dataset")
    parser.add_argument("--rows", type=int, default=50000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--city", type=str, default="Bengaluru")
    parser.add_argument("--output", type=Path, default=Path("data/raw/crime_incidents_synthetic.csv"))
    args = parser.parse_args()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    df = generate_dataset(args.rows, args.seed, args.city)
    df.to_csv(args.output, index=False)

    print(f"Saved synthetic dataset: {args.output} ({len(df)} rows)")
    print(df.head(3).to_string(index=False))


if __name__ == "__main__":
    main()
