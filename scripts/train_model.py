from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


FEATURES = [
    "latitude",
    "longitude",
    "hour",
    "day_of_week",
    "month",
    "crime_type",
    "weather",
    "population_density",
]
TARGET = "hotspot_label"


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["timestamp"] = pd.to_datetime(out["timestamp"])
    out["hour"] = out["timestamp"].dt.hour
    out["day_of_week"] = out["timestamp"].dt.dayofweek
    out["month"] = out["timestamp"].dt.month
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Train crime hotspot model")
    parser.add_argument("--input", type=Path, default=Path("data/raw/crime_incidents_synthetic.csv"))
    parser.add_argument("--model-out", type=Path, default=Path("artifacts/models/hotspot_model.joblib"))
    parser.add_argument("--report-out", type=Path, default=Path("artifacts/reports/model_report.json"))
    parser.add_argument("--processed-out", type=Path, default=Path("data/processed/crime_incidents_processed.csv"))
    args = parser.parse_args()

    df = pd.read_csv(args.input)
    df = add_time_features(df)

    X = df[FEATURES]
    y = df[TARGET]

    numeric_features = ["latitude", "longitude", "hour", "day_of_week", "month", "population_density"]
    categorical_features = ["crime_type", "weather"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric_features),
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
        ]
    )

    model = RandomForestClassifier(
        n_estimators=240,
        max_depth=18,
        min_samples_split=6,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
        class_weight="balanced_subsample",
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", model),
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]

    accuracy = float(accuracy_score(y_test, y_pred))
    roc_auc = float(roc_auc_score(y_test, y_prob))
    report = classification_report(y_test, y_pred, output_dict=True)

    args.model_out.parent.mkdir(parents=True, exist_ok=True)
    args.report_out.parent.mkdir(parents=True, exist_ok=True)
    args.processed_out.parent.mkdir(parents=True, exist_ok=True)

    training_artifact = {
        "model": pipeline,
        "features": FEATURES,
        "threshold": 0.62,
        "city": str(df["city"].iloc[0]) if "city" in df.columns and not df.empty else "Unknown",
    }
    joblib.dump(training_artifact, args.model_out)

    payload = {
        "rows_total": int(len(df)),
        "rows_train": int(len(X_train)),
        "rows_test": int(len(X_test)),
        "accuracy": round(accuracy, 4),
        "roc_auc": round(roc_auc, 4),
        "positive_rate": round(float(np.mean(y)), 4),
        "classification_report": report,
    }

    with args.report_out.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    df.to_csv(args.processed_out, index=False)

    print(f"Saved model: {args.model_out}")
    print(f"Saved report: {args.report_out}")
    print(f"Accuracy={accuracy:.4f} ROC-AUC={roc_auc:.4f}")


if __name__ == "__main__":
    main()
