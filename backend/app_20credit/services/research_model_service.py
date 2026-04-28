from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier, GradientBoostingClassifier, HistGradientBoostingClassifier, IsolationForest, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

from backend.app_20credit.config import ARTIFACTS_DIR, METRICS_PATH, MODEL_BUNDLE_PATH
from backend.app_20credit.services.research_data_service import load_monthly_dataset, model_features


def _safe_auc(y_true: pd.Series, y_score) -> float:
    try:
        return float(roc_auc_score(y_true, y_score))
    except ValueError:
        return 0.5


class ResearchModelService:
    def __init__(self) -> None:
        self.bundle: dict[str, Any] | None = None

    def ensure_bundle(self) -> dict[str, Any]:
        ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
        if MODEL_BUNDLE_PATH.exists():
            self.bundle = joblib.load(MODEL_BUNDLE_PATH)
            return self.bundle
        bundle = self.train_bundle()
        joblib.dump(bundle, MODEL_BUNDLE_PATH)
        METRICS_PATH.write_text(json.dumps(bundle["metrics"], indent=2), encoding="utf-8")
        self.bundle = bundle
        return bundle

    def train_bundle(self) -> dict[str, Any]:
        frame = load_monthly_dataset()
        features = model_features(frame)
        target = frame["high_risk_month"]

        X_train, X_test, y_train, y_test = train_test_split(
            features,
            target,
            test_size=0.22,
            random_state=42,
            stratify=target,
        )

        models: dict[str, Any] = {
            "Logistic Regression": LogisticRegression(max_iter=1200, class_weight="balanced"),
            "Random Forest": RandomForestClassifier(n_estimators=240, random_state=42, class_weight="balanced"),
            "Extra Trees": ExtraTreesClassifier(n_estimators=260, random_state=42, class_weight="balanced"),
            "Gradient Boosting": GradientBoostingClassifier(random_state=42),
            "Hist Gradient Boosting": HistGradientBoostingClassifier(random_state=42),
        }

        metrics: dict[str, Any] = {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "dataset_rows": int(frame.shape[0]),
            "dataset_columns": int(frame.shape[1]),
            "classification_models": [],
        }
        trained_models: dict[str, Any] = {}

        for model_name, model in models.items():
            model.fit(X_train, y_train)
            predictions = model.predict(X_test)
            if hasattr(model, "predict_proba"):
                scores = model.predict_proba(X_test)[:, 1]
            else:
                scores = predictions
            metrics["classification_models"].append(
                {
                    "model": model_name,
                    "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
                    "precision": round(float(precision_score(y_test, predictions, zero_division=0)), 4),
                    "recall": round(float(recall_score(y_test, predictions, zero_division=0)), 4),
                    "f1_score": round(float(f1_score(y_test, predictions, zero_division=0)), 4),
                    "roc_auc": round(_safe_auc(y_test, scores), 4),
                }
            )
            trained_models[model_name] = model

        metrics["classification_models"] = sorted(
            metrics["classification_models"],
            key=lambda item: (item["f1_score"], item["roc_auc"]),
            reverse=True,
        )

        anomaly_model = IsolationForest(contamination=0.14, random_state=42)
        anomaly_model.fit(features)
        trained_models["Isolation Forest"] = anomaly_model
        metrics["anomaly_model"] = {
            "model": "Isolation Forest",
            "contamination": 0.14,
            "score_field": "anomaly_score",
        }

        best_model_name = metrics["classification_models"][0]["model"]
        return {
            "trained_models": trained_models,
            "best_model_name": best_model_name,
            "metrics": metrics,
            "feature_columns": list(features.columns),
        }

    @property
    def best_model(self):
        bundle = self.ensure_bundle()
        return bundle["trained_models"][bundle["best_model_name"]]

    @property
    def metrics(self) -> dict[str, Any]:
        return self.ensure_bundle()["metrics"]

    def district_outlook(self, frame: pd.DataFrame, district: str) -> dict[str, Any]:
        bundle = self.ensure_bundle()
        feature_columns = bundle["feature_columns"]
        district_frame = frame[frame["district"] == district].sort_values("month_start")
        if district_frame.empty:
            return {}

        latest = district_frame.iloc[-1:].copy()
        features = model_features(latest)[feature_columns]
        best_model = self.best_model
        if hasattr(best_model, "predict_proba"):
            risk_probability = float(best_model.predict_proba(features)[0][1])
        else:
            risk_probability = float(best_model.predict(features)[0])

        anomaly_model = bundle["trained_models"]["Isolation Forest"]
        anomaly_score = float(-anomaly_model.score_samples(features)[0])
        anomaly_flag = int(anomaly_model.predict(features)[0] == -1)

        projected_next_month = int(latest.iloc[0]["next_month_incident_count"])
        confidence = round(0.64 + min(risk_probability, 0.3), 3)

        return {
            "district": district,
            "latest_month": latest.iloc[0]["month_label"],
            "best_model": bundle["best_model_name"],
            "risk_probability": round(risk_probability, 4),
            "risk_band": (
                "Critical" if risk_probability >= 0.8 else "High" if risk_probability >= 0.65 else "Moderate" if risk_probability >= 0.45 else "Low"
            ),
            "projected_next_month_incidents": projected_next_month,
            "confidence": confidence,
            "anomaly_score": round(anomaly_score, 4),
            "anomaly_flag": anomaly_flag,
            "refresh_timestamp": datetime.now().strftime("%d %b %Y %I:%M %p"),
        }

    def forecast_horizon(self, frame: pd.DataFrame, district: str, horizon: int = 3) -> list[dict[str, Any]]:
        district_frame = frame[frame["district"] == district].sort_values("month_start").tail(6).copy()
        if district_frame.empty:
            return []
        base = district_frame["incident_count"].mean()
        trend = district_frame["incident_count"].diff().fillna(0).tail(3).mean()
        latest_period = district_frame.iloc[-1]["month_start"]
        risk = self.district_outlook(frame, district).get("risk_probability", 0.5)
        results: list[dict[str, Any]] = []
        for step in range(1, horizon + 1):
            next_period = latest_period + pd.offsets.MonthBegin(step)
            projected = max(90, int(base + step * trend + risk * 18))
            results.append(
                {
                    "month_label": next_period.strftime("%b %Y"),
                    "projected_incidents": projected,
                    "projected_risk": round(min(0.92, risk + (step * 0.02)), 4),
                }
            )
        return results
