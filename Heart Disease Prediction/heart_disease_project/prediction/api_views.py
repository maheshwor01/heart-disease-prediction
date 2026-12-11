from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .ml_utils import explain_prediction, predict_heart_disease
from .models import HeartPrediction
from .serializers import HeartPredictionInputSerializer, HeartPredictionSerializer


class PredictAPIView(APIView):
    """POST clinical parameters, get back a prediction. Saves to history too."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = HeartPredictionInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        label, probability, model_name = predict_heart_disease(data)
        top_factors = explain_prediction(data, top_n=5)

        instance = HeartPrediction.objects.create(
            user=request.user, prediction=label, probability=probability,
            model_used=model_name, explanation=top_factors, **data,
        )
        return Response(HeartPredictionSerializer(instance).data, status=status.HTTP_201_CREATED)


class HistoryListAPIView(generics.ListAPIView):
    """GET /api/history/ — the authenticated user's own predictions (staff see all)."""
    serializer_class = HeartPredictionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = HeartPrediction.objects.all() if user.is_staff else HeartPrediction.objects.filter(user=user)
        return qs.order_by("-created_at")


class PredictionDetailAPIView(generics.RetrieveAPIView):
    """GET /api/history/<id>/"""
    serializer_class = HeartPredictionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return HeartPrediction.objects.all() if user.is_staff else HeartPrediction.objects.filter(user=user)
