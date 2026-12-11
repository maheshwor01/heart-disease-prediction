from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token
from . import api_views

urlpatterns = [
    path("predict/", api_views.PredictAPIView.as_view(), name="api_predict"),
    path("history/", api_views.HistoryListAPIView.as_view(), name="api_history"),
    path("history/<int:pk>/", api_views.PredictionDetailAPIView.as_view(), name="api_history_detail"),
    path("token/", obtain_auth_token, name="api_token_auth"),
]
