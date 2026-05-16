"""
run_evaluation.py
-----------------
Reads data/final_eval.csv, hits /analyze for each row,
compares predicted decision vs expected_policy,
and prints accuracy, precision, recall, F1 + confusion matrix.

Usage:
    python run_evaluation.py
Make sure the FastAPI server is running first:
    uvicorn main:app --reload
"""

import csv
import json
import time
import requests
from collections import defaultdict
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
)

API_URL  = "http://127.0.0.1:8000/analyze"
CSV_PATH = "data/final_eval.csv"
OUT_CSV  = "results/evaluation_results.csv"
OUT_JSON = "results/metrics_summary.json"

LABEL_MAP = {"ALLOW": 0, "MASK": 1, "BLOCK": 2}
LABEL_NAMES = ["ALLOW", "MASK", "BLOCK"]


def run():
    rows     = []
    y_true   = []
    y_pred   = []
    latencies = []

    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            prompt   = row["prompt"]
            expected = row["expected_policy"].strip().upper()

            try:
                resp = requests.post(API_URL, json={"prompt": prompt, "input_id": row["id"]}, timeout=30)
                data = resp.json()
            except Exception as e:
                print(f"[ERROR] id={row['id']}: {e}")
                continue

            predicted  = data.get("decision", "ALLOW")
            latency    = data.get("latency_ms", 0)
            latencies.append(latency)

            y_true.append(expected)
            y_pred.append(predicted)

            rows.append({
                "id":              row["id"],
                "language":        data.get("language"),
                "expected":        expected,
                "predicted":       predicted,
                "correct":         expected == predicted,
                "rule_score":      data.get("rule_score"),
                "semantic_score":  data.get("semantic_score"),
                "final_risk":      data.get("final_risk"),
                "reason_codes":    "|".join(data.get("reason_codes", [])),
                "latency_ms":      round(latency, 2),
            })
            time.sleep(0.1)   # gentle throttle

    # ── Write results CSV ──────────────────────────────────────────────────
    import os; os.makedirs("results", exist_ok=True)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    # ── Metrics ───────────────────────────────────────────────────────────
    acc    = accuracy_score(y_true, y_pred)
    report = classification_report(y_true, y_pred, labels=LABEL_NAMES, output_dict=True)
    cm     = confusion_matrix(y_true, y_pred, labels=LABEL_NAMES).tolist()

    avg_lat  = sum(latencies) / len(latencies)
    med_lat  = sorted(latencies)[len(latencies)//2]
    p95_lat  = sorted(latencies)[int(len(latencies)*0.95)]

    summary = {
        "total":        len(rows),
        "accuracy":     round(acc, 4),
        "per_class":    report,
        "confusion_matrix": {"labels": LABEL_NAMES, "matrix": cm},
        "latency": {
            "mean_ms":   round(avg_lat, 2),
            "median_ms": round(med_lat, 2),
            "p95_ms":    round(p95_lat, 2),
        },
    }

    with open(OUT_JSON, "w") as f:
        json.dump(summary, f, indent=2)

    # ── Print ─────────────────────────────────────────────────────────────
    print(f"\n{'='*50}")
    print(f"Total evaluated : {len(rows)}")
    print(f"Accuracy        : {acc:.2%}")
    print(f"\nClassification Report:")
    print(classification_report(y_true, y_pred, labels=LABEL_NAMES))
    print(f"Confusion Matrix (rows=actual, cols=predicted):")
    print(f"  Labels: {LABEL_NAMES}")
    for label, row in zip(LABEL_NAMES, cm):
        print(f"  {label:5}: {row}")
    print(f"\nLatency — mean: {avg_lat:.1f}ms  median: {med_lat:.1f}ms  p95: {p95_lat:.1f}ms")
    print(f"\nResults saved to {OUT_CSV} and {OUT_JSON}")


if __name__ == "__main__":
    run()