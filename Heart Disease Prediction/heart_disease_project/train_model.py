"""
train_model.py
----------------
Advanced training pipeline for the Heart Disease Prediction system.

- Trains and compares 5 models (Logistic Regression, Decision Tree, KNN,
  Random Forest, Gradient Boosting) using 5-fold cross-validation.
- Selects the best model automatically.
- Computes ROC-AUC, precision, recall, F1, and a confusion matrix for the
  final held-out test set.
- Extracts global feature importance (works for both linear and tree models).
- Saves everything (model, scaler, feature list, metrics, feature importance)
  to prediction/ml_model/ so the Django app can load and display all of it.

Run:
    python train_model.py
"""

import json
import os
import numpy as np
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, roc_curve,
)

FEATURE_COLUMNS = [
    "age", "sex", "cp", "trestbps", "chol", "fbs", "restecg",
    "thalach", "exang", "oldpeak", "slope", "ca", "thal",
]

FEATURE_LABELS = {
    "age": "Age", "sex": "Sex", "cp": "Chest Pain Type", "trestbps": "Resting BP",
    "chol": "Cholesterol", "fbs": "Fasting Blood Sugar", "restecg": "Rest ECG",
    "thalach": "Max Heart Rate", "exang": "Exercise Angina", "oldpeak": "Oldpeak",
    "slope": "Slope", "ca": "Major Vessels (CA)", "thal": "Thalassemia",
}

MODEL_DIR = "prediction/ml_model"


def get_feature_importance(model, feature_columns):
    """Works for linear models (coef_) and tree ensembles (feature_importances_)."""
    if hasattr(model, "feature_importances_"):
        importances = model.feature_importances_
    elif hasattr(model, "coef_"):
        importances = np.abs(model.coef_[0])
    else:
        return []
    importances = importances / importances.sum()
    pairs = sorted(zip(feature_columns, importances), key=lambda x: -x[1])
    return [{"feature": f, "label": FEATURE_LABELS.get(f, f), "importance": round(float(v), 4)} for f, v in pairs]


def main():
    df = pd.read_csv("heart.csv")
    df.columns = [c.strip() for c in df.columns]

    X = df[FEATURE_COLUMNS]
    y = df["target"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000),
        "Decision Tree": DecisionTreeClassifier(random_state=42, max_depth=5),
        "KNN": KNeighborsClassifier(n_neighbors=7),
        "Random Forest": RandomForestClassifier(n_estimators=300, random_state=42, max_depth=6),
        "Gradient Boosting": GradientBoostingClassifier(random_state=42, n_estimators=150, max_depth=3),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    leaderboard = []

    for name, model in models.items():
        model.fit(X_train_scaled, y_train)
        preds = model.predict(X_test_scaled)
        proba = model.predict_proba(X_test_scaled)[:, 1]

        cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=cv, scoring="accuracy")

        leaderboard.append({
            "model": name,
            "cv_accuracy_mean": round(cv_scores.mean(), 4),
            "cv_accuracy_std": round(cv_scores.std(), 4),
            "test_accuracy": round(accuracy_score(y_test, preds), 4),
            "precision": round(precision_score(y_test, preds), 4),
            "recall": round(recall_score(y_test, preds), 4),
            "f1_score": round(f1_score(y_test, preds), 4),
            "roc_auc": round(roc_auc_score(y_test, proba), 4),
        })
        print(f"{name:20s} | CV Acc: {cv_scores.mean():.3f} | Test Acc: {accuracy_score(y_test, preds):.3f} | ROC-AUC: {roc_auc_score(y_test, proba):.3f}")

    leaderboard.sort(key=lambda r: r["cv_accuracy_mean"], reverse=True)
    best_name = leaderboard[0]["model"]
    best_model = models[best_name]
    print(f"\nBest model selected: {best_name}")

    best_preds = best_model.predict(X_test_scaled)
    best_proba = best_model.predict_proba(X_test_scaled)[:, 1]
    cm = confusion_matrix(y_test, best_preds).tolist()
    fpr, tpr, _ = roc_curve(y_test, best_proba)
    roc_points = [{"fpr": round(float(f), 4), "tpr": round(float(t), 4)} for f, t in zip(fpr, tpr)]

    feature_importance = get_feature_importance(best_model, FEATURE_COLUMNS)

    metrics = {
        "best_model": best_name,
        "leaderboard": leaderboard,
        "confusion_matrix": cm,
        "confusion_labels": ["Low Risk (0)", "High Risk (1)"],
        "roc_curve": roc_points,
        "feature_importance": feature_importance,
        "dataset_size": len(df),
        "train_size": len(X_train),
        "test_size": len(X_test),
    }

    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(best_model, os.path.join(MODEL_DIR, "heart_model.pkl"))
    joblib.dump(scaler, os.path.join(MODEL_DIR, "scaler.pkl"))
    joblib.dump(FEATURE_COLUMNS, os.path.join(MODEL_DIR, "feature_columns.pkl"))
    joblib.dump(best_name, os.path.join(MODEL_DIR, "model_name.pkl"))

    # Also save a linear "explainer" (logistic regression) for per-prediction
    # coefficient-based explanations, regardless of which model wins overall.
    explainer = LogisticRegression(max_iter=1000)
    explainer.fit(X_train_scaled, y_train)
    joblib.dump(explainer, os.path.join(MODEL_DIR, "explainer.pkl"))

    with open(os.path.join(MODEL_DIR, "metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"\nSaved model, scaler, explainer, and metrics.json to {MODEL_DIR}/")


if __name__ == "__main__":
    main()
