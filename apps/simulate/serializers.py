# DRF Modules
from rest_framework.serializers import (
    ModelSerializer,
)

# Project Modules
from .models import (
    Vehicle, 
    GPSPoint, 
    Event
)

class GPSPointSerializer(ModelSerializer):

    class Meta: 
        """
        Customization of the Serializer metadata
        """
        model = GPSPoint
        fields = (
            'vehicle',
            'lat',
            'lng',
            'speed',
            'heading',
            'timestamp',
        )



    