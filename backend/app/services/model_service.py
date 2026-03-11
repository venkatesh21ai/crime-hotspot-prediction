from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from backend.app.core.config import MODEL_PATH


class HotspotModelService:
    def __init__(self, model_path: Path = MODEL_PATH) -> None:
        self.model_path = model_path
        self.artifact: dict[str, Any] | None = None

    def load(self) -> None:
        self.artifact = joblib.load(self.model_path)

    @property
    def model(self):
        if self.artifact is None:
            raise RuntimeError("Model not loaded")
        return self.artifact["model"]

    def predict(self, payload: dict[str, Any]) -> dict[str, Any]:
        df = pd.DataFrame([payload])
        prob = float(self.model.predict_proba(df)[0][1])
        pred = int(prob >= 0.62)
        severity = "Critical" if prob >= 0.80 else "High" if prob >= 0.62 else "Medium" if prob >= 0.45 else "Low"
        return {
            "hotspot_probability": round(prob, 4),
            "hotspot_prediction": pred,
            "severity_band": severity,
        }
