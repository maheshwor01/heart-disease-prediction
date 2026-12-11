from django.conf import settings
from django.db import models


class HeartPrediction(models.Model):
    SEX_CHOICES = [(1, "Male"), (0, "Female")]
    YES_NO_CHOICES = [(1, "Yes"), (0, "No")]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="predictions", null=True, blank=True,
    )

    name = models.CharField(max_length=150)
    age = models.FloatField()
    sex = models.IntegerField(choices=SEX_CHOICES)
    cp = models.IntegerField(help_text="Chest Pain Type (0-3)")
    trestbps = models.FloatField(verbose_name="Resting BP")
    chol = models.FloatField(verbose_name="Cholesterol")
    fbs = models.IntegerField(choices=YES_NO_CHOICES, verbose_name="Fasting Blood Sugar > 120")
    restecg = models.IntegerField(help_text="Rest ECG (0-2)")
    thalach = models.FloatField(verbose_name="Max Heart Rate")
    exang = models.IntegerField(choices=YES_NO_CHOICES, verbose_name="Exercise Angina")
    oldpeak = models.FloatField()
    slope = models.IntegerField(help_text="Slope (0-2)")
    ca = models.IntegerField(verbose_name="CA (major vessels 0-3)")
    thal = models.IntegerField(verbose_name="Thalassemia (1-3)")

    prediction = models.CharField(max_length=50)
    probability = models.FloatField(help_text="Probability (%) of high risk")
    model_used = models.CharField(max_length=100, blank=True, default="")
    explanation = models.JSONField(blank=True, null=True, help_text="Top contributing factors for this prediction")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Heart Prediction"
        verbose_name_plural = "Heart Predictions"

    def __str__(self):
        return f"{self.age} yrs - {self.prediction}"

    @property
    def is_high_risk(self):
        return "High" in self.prediction
