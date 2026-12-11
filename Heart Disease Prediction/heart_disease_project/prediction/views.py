from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponse, Http404
from django.shortcuts import get_object_or_404, render

from .forms import HeartPredictionForm
from .ml_utils import explain_prediction, get_metrics, predict_heart_disease
from .models import HeartPrediction
from .reports import generate_prediction_pdf


@login_required
def home(request):
    """Home page: shows the input form and, on POST, runs the prediction."""
    result = None
    if request.method == "POST":
        form = HeartPredictionForm(request.POST)
        if form.is_valid():
            instance = form.save(commit=False)
            instance.user = request.user

            feature_data = {
                "age": form.cleaned_data["age"],
                "sex": form.cleaned_data["sex"],
                "cp": form.cleaned_data["cp"],
                "trestbps": form.cleaned_data["trestbps"],
                "chol": form.cleaned_data["chol"],
                "fbs": form.cleaned_data["fbs"],
                "restecg": form.cleaned_data["restecg"],
                "thalach": form.cleaned_data["thalach"],
                "exang": form.cleaned_data["exang"],
                "oldpeak": form.cleaned_data["oldpeak"],
                "slope": form.cleaned_data["slope"],
                "ca": form.cleaned_data["ca"],
                "thal": form.cleaned_data["thal"],
            }

            label, probability, model_name = predict_heart_disease(feature_data)
            top_factors = explain_prediction(feature_data, top_n=5)

            instance.prediction = label
            instance.probability = probability
            instance.model_used = model_name
            instance.explanation = top_factors
            instance.save()

            result = {
                "label": label, "probability": probability, "name": instance.name,
                "model_used": model_name, "top_factors": top_factors, "id": instance.id,
            }
            messages.success(request, "Prediction generated successfully.")
            form = HeartPredictionForm()
    else:
        form = HeartPredictionForm()

    return render(request, "prediction/home.html", {"form": form, "result": result})


@login_required
def history(request):
    """Prediction History: staff see everyone's records, patients see only their own."""
    filter_type = request.GET.get("filter", "all")
    qs = HeartPrediction.objects.all() if request.user.is_staff else HeartPrediction.objects.filter(user=request.user)

    if filter_type == "high":
        qs = qs.filter(prediction__icontains="High")
    elif filter_type == "low":
        qs = qs.filter(prediction__icontains="Low")

    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request, "prediction/history.html",
        {"page_obj": page_obj, "filter_type": filter_type},
    )


@login_required
def prediction_detail(request, pk):
    """Detail view for a single prediction, with its explanation factors."""
    obj = get_object_or_404(HeartPrediction, pk=pk)
    if not request.user.is_staff and obj.user_id != request.user.id:
        raise Http404
    return render(request, "prediction/detail.html", {"obj": obj})


@login_required
def download_report(request, pk):
    """Generates and streams a PDF report for a single prediction."""
    obj = get_object_or_404(HeartPrediction, pk=pk)
    if not request.user.is_staff and obj.user_id != request.user.id:
        raise Http404
    pdf_bytes = generate_prediction_pdf(obj)
    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="heart_report_{obj.id}.pdf"'
    return response


@login_required
def dashboard(request):
    """Analytics dashboard: risk distribution, model leaderboard, feature importance."""
    qs = HeartPrediction.objects.all() if request.user.is_staff else HeartPrediction.objects.filter(user=request.user)

    total = qs.count()
    high_risk = qs.filter(prediction__icontains="High").count()
    low_risk = total - high_risk

    age_buckets = {"<30": 0, "30-45": 0, "46-60": 0, "60+": 0}
    for age in qs.values_list("age", flat=True):
        if age < 30:
            age_buckets["<30"] += 1
        elif age < 46:
            age_buckets["30-45"] += 1
        elif age < 61:
            age_buckets["46-60"] += 1
        else:
            age_buckets["60+"] += 1

    recent = list(qs.order_by("created_at").values_list("created_at", "prediction"))
    trend_labels = [d.strftime("%b %d") for d, _ in recent[-15:]]
    trend_high = []
    trend_low = []
    running_high, running_low = 0, 0
    for d, p in recent[-15:]:
        if "High" in p:
            running_high += 1
        else:
            running_low += 1
        trend_high.append(running_high)
        trend_low.append(running_low)

    context = {
        "total": total,
        "high_risk": high_risk,
        "low_risk": low_risk,
        "age_labels": list(age_buckets.keys()),
        "age_values": list(age_buckets.values()),
        "trend_labels": trend_labels,
        "trend_high": trend_high,
        "trend_low": trend_low,
        "metrics": get_metrics(),
    }
    return render(request, "prediction/dashboard.html", context)


def parameter_details(request):
    """Static reference page explaining each medical parameter."""
    rows = [
        {"param": "Chest Pain Type (cp)", "range": "0–2 normal", "meaning": "Asymptomatic — often linked to silent heart disease."},
        {"param": "Resting BP (trestbps)", "range": "90–120 mmHg", "meaning": "High blood pressure (Hypertension Stage 2)."},
        {"param": "Cholesterol (chol)", "range": "<200 mg/dL", "meaning": "High cholesterol increases plaque buildup risk."},
        {"param": "Fasting Blood Sugar (fbs)", "range": "≤120 mg/dL", "meaning": "Above 120 mg/dL — possible diabetes risk."},
        {"param": "Rest ECG (restecg)", "range": "0 normal", "meaning": "Left ventricular hypertrophy — heart muscle thickening."},
        {"param": "Max Heart Rate (thalach)", "range": "~160 bpm for age 60", "meaning": "Lower than expected — reduced exercise tolerance."},
        {"param": "Exercise Angina (exang)", "range": "No (0)", "meaning": "Pain/discomfort during exercise — major risk factor."},
        {"param": "Oldpeak", "range": "0.0", "meaning": "Significant ST depression — abnormal ECG finding."},
        {"param": "Slope", "range": "0 normal", "meaning": "Downsloping — strong heart disease indicator."},
        {"param": "CA (major vessels)", "range": "0", "meaning": "Two blocked/narrowed vessels detected."},
        {"param": "Thalassemia (thal)", "range": "1 normal", "meaning": "Reversible defect — linked to coronary artery disease."},
    ]
    return render(request, "prediction/parameter_details.html", {"rows": rows})
