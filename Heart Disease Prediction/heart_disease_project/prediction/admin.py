from django.contrib import admin
from .models import HeartPrediction


@admin.register(HeartPrediction)
class HeartPredictionAdmin(admin.ModelAdmin):
    list_display = ("prediction", "name", "user", "age", "sex", "cp", "trestbps", "chol", "probability", "model_used", "created_at")
    list_filter = ("prediction", "sex", "cp", "model_used", "created_at")
    search_fields = ("name", "user__username")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)
