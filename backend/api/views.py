import json

import joblib
import tensorflow as tf
from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.response import Response

from .models import Designs, ReferencesCars
from .serializers import DesignsSerializer, ReferencesCarsSerializer

models_dir = settings.BASE_DIR.parent/"ml"/"models"
with open(models_dir / "feature_list.json", "r") as file:
    feature_list = json.load(file)

with open(models_dir/ "min_max_values.json", "r") as file:
    parameters_range = json.load(file)

scaler = joblib.load(models_dir / "scaler.joblib")
encoder = joblib.load(models_dir / "encoder.joblib")
model = tf.keras.models.load_model(models_dir / "drag_model.keras")

# Create your views here.
@api_view(['GET'])
def health(request):
    data = {'status':"ok"}
    return Response(status=status.HTTP_200_OK, data=data)

class DesignListView(ListAPIView):
    queryset = Designs.objects.all().order_by('design_id')
    serializer_class = DesignsSerializer

class ReferenceCarsView(ListAPIView):
    queryset = ReferencesCars.objects.all().order_by('make','model','year')
    serializer_class = ReferencesCarsSerializer

class DesignDetailView(RetrieveAPIView):
    queryset = Designs.objects.all()
    serializer_class = DesignsSerializer
    lookup_field = 'design_id'

@api_view(['GET'])
def parameters(request):
    sliders = []
    for name, limits in parameters_range.items():
        if limits["min"] <= 0 <= limits["max"]:
            default = 0
        else:
            default = (limits["max"] + limits["min"]) / 2
        sliders.append({"name":name, "label":name[2:].replace("_"," "), "min": limits['min'], "max":limits['max'], "default":default})
    return Response({"parameters":sliders, "body_types":encoder.categories_[0].tolist(), "wheel_type": encoder.categories_[1].tolist()})

@api_view(['POST'])
def predict(request):
    return Response(request.data)