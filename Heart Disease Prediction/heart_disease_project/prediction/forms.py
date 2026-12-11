from django import forms
from .models import HeartPrediction


class HeartPredictionForm(forms.ModelForm):
    sex = forms.ChoiceField(choices=[(1, "Male"), (0, "Female")], widget=forms.Select(attrs={"class": "form-control"}))
    fbs = forms.ChoiceField(choices=[(1, "Yes"), (0, "No")], label="Fasting BS > 120",
                             widget=forms.Select(attrs={"class": "form-control"}))
    exang = forms.ChoiceField(choices=[(1, "Yes"), (0, "No")], label="Exercise Angina",
                               widget=forms.Select(attrs={"class": "form-control"}))

    class Meta:
        model = HeartPrediction
        fields = [
            "name", "age", "sex", "cp", "trestbps", "chol", "fbs",
            "restecg", "thalach", "exang", "oldpeak", "slope", "ca", "thal",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter your full name"}),
            "age": forms.NumberInput(attrs={"class": "form-control", "placeholder": "e.g. 45"}),
            "cp": forms.NumberInput(attrs={"class": "form-control", "placeholder": "0-3"}),
            "trestbps": forms.NumberInput(attrs={"class": "form-control", "placeholder": "e.g. 120"}),
            "chol": forms.NumberInput(attrs={"class": "form-control", "placeholder": "e.g. 200"}),
            "restecg": forms.NumberInput(attrs={"class": "form-control", "placeholder": "0-2"}),
            "thalach": forms.NumberInput(attrs={"class": "form-control", "placeholder": "e.g. 150"}),
            "oldpeak": forms.NumberInput(attrs={"class": "form-control", "placeholder": "e.g. 1.0", "step": "0.1"}),
            "slope": forms.NumberInput(attrs={"class": "form-control", "placeholder": "0-2"}),
            "ca": forms.NumberInput(attrs={"class": "form-control", "placeholder": "0-3"}),
            "thal": forms.NumberInput(attrs={"class": "form-control", "placeholder": "1-3"}),
        }
        labels = {
            "cp": "Chest Pain Type (0-3)",
            "trestbps": "Resting BP",
            "chol": "Cholesterol",
            "restecg": "Rest ECG (0-2)",
            "thalach": "Max Heart Rate",
            "slope": "Slope (0-2)",
            "ca": "CA (0-3)",
            "thal": "Thal (1-3)",
        }
