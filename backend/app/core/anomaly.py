"""IsolationForest-based anomaly detection for fiat datasets."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


def detect_anomalies(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Run IsolationForest on numeric features and return the annotated frame.

    Adds: Risk_Score (0..1), Is_Outlier (bool).
    Returns (annotated_df, summary).
    """
    work = df.copy()
    numeric_cols = [c for c in work.columns if pd.api.types.is_numeric_dtype(work[c])]

    summary = {
        "method": "heuristic",
        "flagged_count": 0,
        "high_risk_count": 0,
        "total": int(len(work)),
        "score_col": None,
    }

    if len(numeric_cols) < 2 or len(work) < 10:
        # Fallback: tax-rate heuristic when possible.
        if {"Annual_Income", "Tax_Paid"}.issubset(work.columns):
            work = work.dropna(subset=["Annual_Income", "Tax_Paid"])
            work = work[work["Annual_Income"] > 0]
            work["Risk_Score"] = (
                1 - (work["Tax_Paid"] / work["Annual_Income"]).clip(0, 1)
            ).round(3)
            summary["method"] = "tax-rate heuristic (insufficient data for ML)"
            summary["score_col"] = "Risk_Score"
            summary["flagged_count"] = int((work["Risk_Score"] >= 0.85).sum())
            summary["high_risk_count"] = int((work["Risk_Score"] >= 0.7).sum())
        return work, summary

    # Add a tax-rate feature when the columns exist.
    feature_cols = list(numeric_cols)
    if {"Annual_Income", "Tax_Paid"}.issubset(numeric_cols):
        safe = work["Annual_Income"].replace(0, np.nan)
        work["Tax_Rate"] = (work["Tax_Paid"] / safe).fillna(0).clip(-1, 1)
        feature_cols = numeric_cols + ["Tax_Rate"]

    X = work[feature_cols].fillna(0)
    model = IsolationForest(n_estimators=150, contamination="auto", random_state=42)
    raw = model.fit_predict(X)
    scores = -model.decision_function(X)

    lo, hi = float(scores.min()), float(scores.max())
    norm = (scores - lo) / (hi - lo) if hi > lo else np.zeros_like(scores)
    work["Risk_Score"] = norm.round(3)
    work["Is_Outlier"] = raw == -1

    summary.update(
        method="IsolationForest (150 trees)",
        score_col="Risk_Score",
        flagged_count=int(work["Is_Outlier"].sum()),
        high_risk_count=int((work["Risk_Score"] >= 0.7).sum()),
    )
    return work, summary
