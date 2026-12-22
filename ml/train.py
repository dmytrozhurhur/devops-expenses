import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

DATASET = Path(__file__).parent / "dataset.csv"

def load_dataset(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return [r["description"] for r in rows], [r["category"] for r in rows]

def build_model():
    return make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)),
        MultinomialNB(alpha=0.1),
    )

def train(out_dir, dataset=DATASET):
    texts, labels = load_dataset(dataset)
    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.25, random_state=42, stratify=labels
    )
    model = build_model().fit(x_train, y_train)
    metrics = {
        "accuracy": round(float(accuracy_score(y_test, model.predict(x_test))), 4),
        "train_size": len(x_train),
        "test_size": len(x_test),
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    joblib.dump(build_model().fit(texts, labels), out / "model.joblib")
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Навчання моделі категорій витрат")
    parser.add_argument("--out", default="model", help="куди зберегти модель і метрики")
    print(json.dumps(train(parser.parse_args().out), indent=2))
