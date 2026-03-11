from __future__ import annotations

import json
from difflib import get_close_matches
from pathlib import Path
from typing import Any

import pandas as pd

from backend.app.core.config import DATA_PATH, REPORT_PATH


CITY_GAZETTEER = {
    "bengaluru": (12.9716, 77.5946),
    "bangalore": (12.9716, 77.5946),
    "chennai": (13.0827, 80.2707),
    "mumbai": (19.0760, 72.8777),
    "delhi": (28.6139, 77.2090),
    "new delhi": (28.6139, 77.2090),
    "hyderabad": (17.3850, 78.4867),
    "kolkata": (22.5726, 88.3639),
    "pune": (18.5204, 73.8567),
    "ahmedabad": (23.0225, 72.5714),
    "jaipur": (26.9124, 75.7873),
    "lucknow": (26.8467, 80.9462),
    "kochi": (9.9312, 76.2673),
    "coimbatore": (11.0168, 76.9558),
    "visakhapatnam": (17.6868, 83.2185),
}


def load_dataset(path: Path = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


def load_training_report(path: Path = REPORT_PATH) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def compute_hotspots(df: pd.DataFrame, top_n: int = 25) -> list[dict[str, Any]]:
    grouped = (
        df.assign(grid_lat=df["latitude"].round(3), grid_lon=df["longitude"].round(3))
        .groupby(["grid_lat", "grid_lon"], as_index=False)
        .agg(
            incidents=("hotspot_label", "size"),
            avg_risk=("risk_score", "mean"),
            hotspot_rate=("hotspot_label", "mean"),
        )
        .sort_values(["hotspot_rate", "incidents", "avg_risk"], ascending=False)
        .head(top_n)
    )

    return [
        {
            "latitude": float(row.grid_lat),
            "longitude": float(row.grid_lon),
            "incidents": int(row.incidents),
            "avg_risk": round(float(row.avg_risk), 4),
            "hotspot_rate": round(float(row.hotspot_rate), 4),
        }
        for row in grouped.itertuples()
    ]


def resolve_location_name(df: pd.DataFrame, location_name: str) -> dict[str, Any] | None:
    if not location_name:
        return None

    query = location_name.strip().lower()
    if not query:
        return None

    zone_centroids = (
        df.groupby("zone", as_index=False)
        .agg(latitude=("latitude", "mean"), longitude=("longitude", "mean"))
        .assign(name=lambda x: x["zone"])
    )

    city_centroids = (
        df.groupby("city", as_index=False)
        .agg(latitude=("latitude", "mean"), longitude=("longitude", "mean"))
        .assign(name=lambda x: x["city"])
        if "city" in df.columns
        else pd.DataFrame(columns=["name", "latitude", "longitude"])
    )

    combined = pd.concat(
        [
            zone_centroids[["name", "latitude", "longitude"]],
            city_centroids[["name", "latitude", "longitude"]],
        ],
        ignore_index=True,
    ).drop_duplicates(subset=["name"])

    names = combined["name"].astype(str).tolist()
    lower_map = {n.lower(): n for n in names}

    if query in lower_map:
        exact = combined[combined["name"].str.lower() == query].iloc[0]
        return {
            "name": str(exact["name"]),
            "latitude": float(exact["latitude"]),
            "longitude": float(exact["longitude"]),
        }

    contains = combined[combined["name"].str.lower().str.contains(query, regex=False)]
    if not contains.empty:
        row = contains.iloc[0]
        return {
            "name": str(row["name"]),
            "latitude": float(row["latitude"]),
            "longitude": float(row["longitude"]),
        }

    fuzzy = get_close_matches(query, list(lower_map.keys()), n=1, cutoff=0.6)
    if fuzzy:
        best_name = lower_map[fuzzy[0]]
        row = combined[combined["name"] == best_name].iloc[0]
        return {
            "name": str(row["name"]),
            "latitude": float(row["latitude"]),
            "longitude": float(row["longitude"]),
        }

    if query in CITY_GAZETTEER:
        lat, lon = CITY_GAZETTEER[query]
        return {
            "name": location_name.strip().title(),
            "latitude": float(lat),
            "longitude": float(lon),
        }

    fuzzy_city = get_close_matches(query, list(CITY_GAZETTEER.keys()), n=1, cutoff=0.75)
    if fuzzy_city:
        key = fuzzy_city[0]
        lat, lon = CITY_GAZETTEER[key]
        return {
            "name": key.title(),
            "latitude": float(lat),
            "longitude": float(lon),
        }

    return None


def location_suggestions(df: pd.DataFrame, q: str, limit: int = 8) -> list[str]:
    names = set(df["zone"].astype(str).tolist())
    if "city" in df.columns:
        names.update(df["city"].astype(str).tolist())

    names.update([c.title() for c in CITY_GAZETTEER.keys()])

    query = (q or "").strip().lower()
    all_names = sorted(names)
    if not query:
        return all_names[:limit]

    contains = [n for n in all_names if query in n.lower()]
    if contains:
        return contains[:limit]

    fuzzy = get_close_matches(query, [n.lower() for n in all_names], n=limit, cutoff=0.5)
    lower_to_original = {n.lower(): n for n in all_names}
    return [lower_to_original[x] for x in fuzzy if x in lower_to_original][:limit]


def summary_insights(df: pd.DataFrame) -> dict[str, Any]:
    total = int(len(df))
    hotspot_cases = int(df["hotspot_label"].sum())

    by_type = (
        df.groupby("crime_type", as_index=False)
        .agg(total=("crime_type", "size"), hotspot_rate=("hotspot_label", "mean"))
        .sort_values("total", ascending=False)
    )

    by_zone = (
        df.groupby("zone", as_index=False)
        .agg(total=("zone", "size"), avg_risk=("risk_score", "mean"))
        .sort_values("avg_risk", ascending=False)
    )

    by_hour = (
        df.assign(hour=df["timestamp"].dt.hour)
        .groupby("hour", as_index=False)
        .agg(total=("hour", "size"), hotspot_rate=("hotspot_label", "mean"))
    )

    return {
        "total_incidents": total,
        "hotspot_incidents": hotspot_cases,
        "hotspot_ratio": round(hotspot_cases / max(total, 1), 4),
        "top_crime_types": by_type.to_dict(orient="records"),
        "zone_risk": by_zone.to_dict(orient="records"),
        "hourly_pattern": by_hour.to_dict(orient="records"),
    }


def forecast_incident_series(
    df: pd.DataFrame,
    horizon_days: int = 14,
    zone: str | None = None,
    crime_type: str | None = None,
) -> dict[str, Any]:
    data = df.copy()

    if zone:
        data = data[data["zone"].str.lower() == zone.lower()]
    if crime_type:
        data = data[data["crime_type"].str.lower() == crime_type.lower()]

    if data.empty:
        return {
            "history": [],
            "forecast": [],
            "filters": {"zone": zone, "crime_type": crime_type, "horizon_days": horizon_days},
            "model_notes": "No records available for the selected filters.",
        }

    daily = (
        data.assign(day=data["timestamp"].dt.floor("D"))
        .groupby("day", as_index=False)
        .agg(
            incidents=("hotspot_label", "size"),
            hotspot_rate=("hotspot_label", "mean"),
            avg_risk=("risk_score", "mean"),
        )
        .sort_values("day")
    )

    full_index = pd.date_range(daily["day"].min(), daily["day"].max(), freq="D")
    daily = daily.set_index("day").reindex(full_index).rename_axis("day").reset_index()
    daily["incidents"] = daily["incidents"].fillna(0)
    daily["hotspot_rate"] = daily["hotspot_rate"].ffill().fillna(0)
    daily["avg_risk"] = daily["avg_risk"].ffill().fillna(0)

    daily["rolling_7"] = daily["incidents"].rolling(window=7, min_periods=1).mean()
    daily["rolling_14"] = daily["incidents"].rolling(window=14, min_periods=1).mean()
    daily["trend"] = daily["rolling_7"] - daily["rolling_14"]

    weekly = daily.groupby(daily["day"].dt.dayofweek)["incidents"].mean().to_dict()
    latest_day = daily["day"].max()
    latest_base = float(daily["rolling_7"].iloc[-1])
    latest_trend = float(daily["trend"].iloc[-1])
    latest_hotspot = float(daily["hotspot_rate"].rolling(window=7, min_periods=1).mean().iloc[-1])
    latest_risk = float(daily["avg_risk"].rolling(window=7, min_periods=1).mean().iloc[-1])

    forecast_rows: list[dict[str, Any]] = []
    for offset in range(1, horizon_days + 1):
        future_day = latest_day + pd.Timedelta(days=offset)
        seasonal = float(weekly.get(future_day.dayofweek, latest_base)) - latest_base
        projected_incidents = max(0.0, latest_base + seasonal * 0.35 + latest_trend * 0.55)
        projected_hotspot = min(1.0, max(0.0, latest_hotspot + (latest_trend / max(latest_base, 1.0)) * 0.08))
        projected_risk = min(1.0, max(0.0, latest_risk + (projected_hotspot - 0.5) * 0.06))
        confidence = max(0.52, 0.9 - offset * 0.025)
        forecast_rows.append(
            {
                "date": future_day.strftime("%Y-%m-%d"),
                "predicted_incidents": round(projected_incidents, 2),
                "predicted_hotspot_rate": round(projected_hotspot, 4),
                "predicted_avg_risk": round(projected_risk, 4),
                "confidence": round(confidence, 3),
            }
        )

    history_rows = [
        {
            "date": row.day.strftime("%Y-%m-%d"),
            "incidents": int(row.incidents),
            "hotspot_rate": round(float(row.hotspot_rate), 4),
            "avg_risk": round(float(row.avg_risk), 4),
        }
        for row in daily.tail(30).itertuples()
    ]

    return {
        "history": history_rows,
        "forecast": forecast_rows,
        "filters": {"zone": zone, "crime_type": crime_type, "horizon_days": horizon_days},
        "model_notes": "Forecast uses rolling trend plus weekly seasonality over synthetic incident history.",
    }


def forecast_zone_ranking(df: pd.DataFrame, horizon_days: int = 7) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for zone_name in sorted(df["zone"].dropna().unique().tolist()):
        result = forecast_incident_series(df, horizon_days=horizon_days, zone=zone_name)
        forecast = result["forecast"]
        if not forecast:
            continue

        incidents = sum(item["predicted_incidents"] for item in forecast)
        avg_hotspot = sum(item["predicted_hotspot_rate"] for item in forecast) / len(forecast)
        avg_risk = sum(item["predicted_avg_risk"] for item in forecast) / len(forecast)
        rows.append(
            {
                "zone": zone_name,
                "projected_incidents": round(incidents, 2),
                "projected_hotspot_rate": round(avg_hotspot, 4),
                "projected_avg_risk": round(avg_risk, 4),
            }
        )

    rows.sort(key=lambda item: (item["projected_hotspot_rate"], item["projected_incidents"]), reverse=True)
    return rows[:10]


def forecast_filter_options(df: pd.DataFrame) -> dict[str, list[str]]:
    return {
        "zones": sorted(df["zone"].dropna().astype(str).unique().tolist()),
        "crime_types": sorted(df["crime_type"].dropna().astype(str).unique().tolist()),
    }
