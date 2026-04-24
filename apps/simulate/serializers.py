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
        Customization of the Serializer metadata for GPSPoint Model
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


class VehicleSerializer(ModelSerializer):
    class Meta:
        """
        Customization of the Serializer metadata for Vehicle Model
        """
        model = Vehicle
        fields = (
            'device_id',
            'driver_name',
            'license_plate',
            'is_online',
        )


class EventSeializer(ModelSerializer):
    class Meta:
        """
        Customization of the Serializer metadata for Event Model
        """
        model = Event
        fields = (
            'vehicle',
            'event_type',
            'severity',
            'lat',
            'lng',
            'timestamp',
            'webhook_sent',
        )

    