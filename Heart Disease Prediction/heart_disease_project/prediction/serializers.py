from rest_framework import serializers
from .models import HeartPrediction


class HeartPredictionInputSerializer(serializers.Serializer):
    """Validates raw clinical input for POST /api/predict/."""
    name = serializers.CharField(max_length=150)
    age = serializers.FloatField()
    sex = serializers.IntegerField(min_value=0, max_value=1)
    cp = serializers.IntegerField(min_value=0, max_value=3)
    trestbps = serializers.FloatField()
    chol = serializers.FloatField()
    fbs = serializers.IntegerField(min_value=0, max_value=1)
    restecg = serializers.IntegerField(min_value=0, max_value=2)
    thalach = serializers.FloatField()
    exang = serializers.IntegerField(min_value=0, max_value=1)
    oldpeak = serializers.FloatField()
    slope = serializers.IntegerField(min_value=0, max_value=2)
    ca = serializers.IntegerField(min_value=0, max_value=3)
    thal = serializers.IntegerField(min_value=1, max_value=3)


class HeartPredictionSerializer(serializers.ModelSerializer):
    class Meta:
        model = HeartPrediction
        fields = [
            "id", "name", "age", "sex", "cp", "trestbps", "chol", "fbs",
            "restecg", "thalach", "exang", "oldpeak", "slope", "ca", "thal",
            "prediction", "probability", "model_used", "explanation", "created_at",
        ]
        read_only_fields = ["prediction", "probability", "model_used", "explanation", "created_at"]
