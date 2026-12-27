from rest_framework import serializers

from .models import Designs, ReferencesCars


class DesignsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Designs
        fields = '__all__'

class ReferencesCarsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReferencesCars
        fields = (
            'make',
            'model',
            'year',
            'cd',
            'frontal_area',
            'source'
        )