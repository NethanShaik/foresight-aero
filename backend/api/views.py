import json

import joblib
import pandas as pd
import tensorflow as tf
from django.conf import settings
from django.db import connection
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

lookup = {i.lower(): i for i in feature_list}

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
        sliders.append({"name":name.lower(), "label":name[2:].replace("_"," "), "min": limits['min'], "max":limits['max'], "default":default})
    return Response({"parameters":sliders, "body_types":encoder.categories_[0].tolist(), "wheel_type": encoder.categories_[1].tolist()})

def validate(data):
    errors = {}
    for name, limits in parameters_range.items():
        value = data.get(name.lower())
        if value is None:
            errors[name.lower()] = "missing"
            continue
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if value < limits["min"] or value > limits["max"]:
                errors[name.lower()] = "out of range"
        else:
            errors[name.lower()] = "must be a number"
    if data.get("body_type") not in encoder.categories_[0]:
        errors["body_type"] = "body type not supported"
    if data.get("wheels_type") not in encoder.categories_[1]:
        errors["wheels_type"] = "wheel type not supported"
    return errors


def build_features(data):
    data = pd.DataFrame([data])
    data = data.rename(columns=lookup)
    categories = ['body_type', "wheels_type"]
    encoded = pd.DataFrame(encoder.transform(data[categories]), columns=encoder.get_feature_names_out())
    data_encoded = pd.concat([data.drop(columns=categories), encoded], axis=1)
    data_encoded = data_encoded[feature_list]
    data_scaled = scaler.transform(data_encoded)
    return data_scaled

@api_view(['POST'])
def predict(request):

    errors = validate(request.data)
    if errors:
        return Response({"errors":errors}, status=status.HTTP_400_BAD_REQUEST)

    data_scaled = build_features(request.data)

    data_tf = tf.convert_to_tensor(data_scaled, dtype='float32')
    result = model(data_tf, training=False)
    cd = float(result.numpy()[0][0])

    reference_cars = ReferencesCars.objects.all()
    closest = sorted(reference_cars, key = lambda i: abs(i.cd - cd))[:3]
    closest_json = ReferencesCarsSerializer(closest, many=True).data

    return Response({"cd":cd, "closest_cars": closest_json}, status=status.HTTP_200_OK)

@api_view(['POST'])
def similar_designs(request):

    errors = validate(request.data)
    if errors:
        return Response({"errors":errors}, status=status.HTTP_400_BAD_REQUEST)
    body_type = request.data["body_type"]
    wheels_type = request.data["wheels_type"]
    data_scaled = build_features(request.data)
    vector = str(data_scaled[0].tolist())

    with connection.cursor() as cursor:
        cursor.execute('select d1.design_id, d1."Drag_Value", d2.embedding <-> %s::vector as distance from designs d1 inner join design_vectors d2 on d1.design_id = d2.design_id where d1.body_type = %s and d1.wheels_type = %s order by distance limit 5',params=[vector, body_type, wheels_type])
        rows = cursor.fetchall()

        return Response({"similar":[{"design":design, "cd":cd_value, "distance": distance} for design, cd_value, distance in rows]}, status=status.HTTP_200_OK)