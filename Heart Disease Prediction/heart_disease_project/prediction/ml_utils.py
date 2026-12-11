"""
Loads the trained ML model + explainer once (singleton pattern) and exposes
helpers used by the Django views:
- predict_heart_disease(): label + probability
- explain_prediction(): top contributing factors for THIS specific patient
- get_metrics(): global model leaderboard / feature importance for the dashboard
"""
import os
import json
import joblib
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "ml_model")

_model = None
_scaler = None
_feature_columns = None
_model_name = None
_explainer = None
_metrics = None

FEATURE_LABELS = {
    "age": "Age", "sex": "Sex", "cp": "Chest Pain Type", "trestbps": "Resting BP",
    "chol": "Cholesterol", "fbs": "Fasting Blood Sugar", "restecg": "Rest ECG",
    "thalach": "Max Heart Rate", "exang": "Exercise Angina", "oldpeak": "Oldpeak",
    "slope": "Slope", "ca": "Major Vessels (CA)", "thal": "Thalassemia",
}


def _load():
    global _model, _scaler, _feature_columns, _model_name, _explainer, _metrics
    if _model is None:
        _model = joblib.load(os.path.join(MODEL_DIR, "heart_model.pkl"))
        _scaler = joblib.load(os.path.join(MODEL_DIR, "scaler.pkl"))
        _feature_columns = joblib.load(os.path.join(MODEL_DIR, "feature_columns.pkl"))
        _model_name = joblib.load(os.path.join(MODEL_DIR, "model_name.pkl"))
        explainer_path = os.path.join(MODEL_DIR, "explainer.pkl")
        _explainer = joblib.load(explainer_path) if os.path.exists(explainer_path) else None
        metrics_path = os.path.join(MODEL_DIR, "metrics.json")
        if os.path.exists(metrics_path):
            with open(metrics_path) as f:
                _metrics = json.load(f)
        else:
            _metrics = {}
    return _model, _scaler, _feature_columns, _model_name, _explainer, _metrics


def _row_df(data: dict, feature_columns):
    return pd.DataFrame([[float(data[col]) for col in feature_columns]], columns=feature_columns)


def predict_heart_disease(data: dict):
    """Returns (label:str, probability_percent:float, model_name:str)."""
    model, scaler, feature_columns, model_name, _, _ = _load()
    row = _row_df(data, feature_columns)
    row_scaled = scaler.transform(row)

    pred = model.predict(row_scaled)[0]
    proba = model.predict_proba(row_scaled)[0][1]

    label = "High risk of Heart Disease" if pred == 1 else "Low risk of Heart Disease"
    return label, round(proba * 100, 2), model_name


def explain_prediction(data: dict, top_n=5):
    """
    Coefficient-based, per-patient explanation: for each feature, contribution
    = logistic-regression coefficient * this patient's standardized value.
    Positive contribution pushes toward "High risk", negative toward "Low risk".
    Returns a list of the top_n most influential factors for this specific patient.
    """
    _, scaler, feature_columns, _, explainer, _ = _load()
    if explainer is None:
        return []

    row = _row_df(data, feature_columns)
    row_scaled = scaler.transform(row)[0]
    coefs = explainer.coef_[0]

    contributions = row_scaled * coefs
    items = []
    for col, contrib in zip(feature_columns, contributions):
        items.append({
            "feature": col,
            "label": FEATURE_LABELS.get(col, col),
            "contribution": round(float(contrib), 3),
            "direction": "increases risk" if contrib > 0 else "lowers risk",
        })
    items.sort(key=lambda x: abs(x["contribution"]), reverse=True)
    top = items[:top_n]

    max_abs = max((abs(i["contribution"]) for i in top), default=1) or 1
    for i in top:
        i["bar_pct"] = round(min(abs(i["contribution"]) / max_abs * 100, 100), 1)

    return top


def get_metrics():
    """Global model leaderboard, confusion matrix, ROC curve, feature importance."""
    _, _, _, _, _, metrics = _load()
    return metrics
