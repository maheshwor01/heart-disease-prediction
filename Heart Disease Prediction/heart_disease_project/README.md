# ❤️ HeartAI Predict — Advanced Heart Disease Prediction System

A full-stack Django + Machine Learning web application that predicts heart
disease risk, explains each prediction, tracks history per user, visualizes
trends on a live dashboard, and exposes everything through a REST API.

## ✨ What's New in the Advanced Version

| Area | Upgrade |
|---|---|
| **Accounts** | Sign up / log in / log out. Each prediction is tied to a user. Patients see only their own history; staff see everyone's. |
| **ML** | 5 models trained & compared (Logistic Regression, Decision Tree, KNN, Random Forest, Gradient Boosting) via 5-fold cross-validation. Best model auto-selected. Metrics (accuracy, precision, recall, F1, ROC-AUC, confusion matrix) saved to `metrics.json`. |
| **Explainability** | Every prediction includes its **top 5 contributing factors**, computed from a logistic-regression coefficient x standardized-value breakdown, shown as directional bars ("increases risk" / "lowers risk"). |
| **Dashboard** | New `/dashboard/` page with Chart.js: risk distribution donut, age-group bar chart, cumulative risk trend line, model leaderboard table, and global feature-importance chart. |
| **PDF Reports** | Every prediction can be downloaded as a formatted PDF report (via `reportlab`) with patient info, parameters, prediction, and top factors. |
| **REST API** | Full Django REST Framework API with token authentication: submit predictions and fetch history programmatically. |
| **UI/UX** | Redesigned navbar, cards, and color system; auth-aware navigation; Bootstrap Icons. |

## Tech Stack

**Frontend / Web Interface**
- Django Templates, Bootstrap 5, Bootstrap Icons
- Chart.js (dashboard visualizations)

**Machine Learning / Backend Logic**
- scikit-learn (Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, KNN)
- NumPy / Pandas for data handling
- joblib for model persistence
- Coefficient-based per-patient explainability

**API**
- Django REST Framework (token auth, serializers, class-based views)

**PDF Generation**
- reportlab

**Database**
- SQLite + Django ORM (swap to PostgreSQL for production)

**Auth**
- Django's built-in `django.contrib.auth`, custom signup/login views

## Project Structure
```
heart_disease_project/
├── heart_prediction_system/     # Django project settings/urls
├── accounts/                    # Signup / login / logout
├── prediction/
│   ├── models.py                # HeartPrediction (now user-linked + explanation JSON)
│   ├── forms.py
│   ├── views.py                 # home / history / detail / dashboard / PDF download
│   ├── ml_utils.py              # predict + explain_prediction + get_metrics
│   ├── reports.py               # PDF report generator (reportlab)
│   ├── serializers.py           # DRF serializers
│   ├── api_views.py             # DRF API views (predict, history)
│   ├── api_urls.py              # /api/... routes
│   ├── admin.py
│   ├── ml_model/                # heart_model.pkl, scaler.pkl, explainer.pkl, metrics.json
│   ├── templates/prediction/    # home, history, detail, dashboard, parameter_details
│   └── static/prediction/css/
├── heart.csv                    # UCI heart disease dataset
├── train_model.py               # Multi-model training + metrics + explainer
├── requirements.txt
└── manage.py
```

## Setup

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open:
- **Home (prediction form):** http://127.0.0.1:8000/  (requires login)
- **Sign up:** http://127.0.0.1:8000/accounts/signup/
- **Dashboard:** http://127.0.0.1:8000/dashboard/
- **History:** http://127.0.0.1:8000/history/
- **Admin:** http://127.0.0.1:8000/admin/

## REST API

All endpoints require authentication (session or token).

**Get a token**
```bash
curl -X POST http://127.0.0.1:8000/api/token/ \
  -d "username=YOUR_USER&password=YOUR_PASS"
```

**Submit a prediction**
```bash
curl -X POST http://127.0.0.1:8000/api/predict/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
        "name": "John Doe", "age": 55, "sex": 1, "cp": 2,
        "trestbps": 140, "chol": 260, "fbs": 1, "restecg": 1,
        "thalach": 120, "exang": 1, "oldpeak": 2.5,
        "slope": 1, "ca": 2, "thal": 2
      }'
```

**Fetch your prediction history**
```bash
curl http://127.0.0.1:8000/api/history/ -H "Authorization: Token YOUR_TOKEN"
```

## Retraining the model
```bash
python train_model.py
```
This regenerates `heart_model.pkl`, `scaler.pkl`, `explainer.pkl`, and `metrics.json`
(the source that powers the dashboard's leaderboard and feature-importance chart).

## Notes
- Default superuser: `admin` / `admin123` — change this before deploying.
- `DEBUG = True` and the SQLite database are fine for local development only.
  For production: set `DEBUG = False`, a real `SECRET_KEY`, proper `ALLOWED_HOSTS`,
  and switch to PostgreSQL.
- This tool is for educational purposes only and is not a medical diagnostic device.
