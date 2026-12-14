"""Завантаження навченої моделі та передбачення категорії."""

import json
import os
from functools import lru_cache
from pathlib import Path

import joblib


def model_dir():
    # У контейнері це /model, на комп'ютері розробника - папка model у проєкті
    return Path(os.getenv("MODEL_DIR", "model"))


@lru_cache(maxsize=1)
def load_model(directory):
    model = joblib.load(directory / "model.joblib")
    metrics = json.loads((directory / "metrics.json").read_text(encoding="utf-8"))
    return model, metrics


def predict_category(description):
    model, metrics = load_model(model_dir())
    probabilities = model.predict_proba([description])[0]
    best = probabilities.argmax()
    return {
        "category": str(model.classes_[best]),
        "confidence": round(float(probabilities[best]), 3),
        "model_accuracy": metrics["accuracy"],
        "model_trained_at": metrics["trained_at"],
    }
