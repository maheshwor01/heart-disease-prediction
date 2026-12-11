from django.urls import path
from . import views

app_name = "prediction"

urlpatterns = [
    path("", views.home, name="home"),
    path("history/", views.history, name="history"),
    path("history/<int:pk>/", views.prediction_detail, name="prediction_detail"),
    path("history/<int:pk>/report/", views.download_report, name="download_report"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("parameters/", views.parameter_details, name="parameter_details"),
]
