# Django Modules
from django.contrib.admin import register, ModelAdmin

# Project Modules
from .models import Vehicle, GPSPoint, Event

@register(Vehicle)
class VehicleModelAdmin(ModelAdmin):
    
    list_display = (
        'device_id', 
        'driver_name', 
        'license_plate', 
        'is_online', 
    )


@register(GPSPoint)
class GPSPointModelAdmin(ModelAdmin):

    list_display = (
        'vehicle',
        'lat',
        'lng',
        'speed',
        'heading',
        'timestamp',
    )


@register(Event)
class EventModelAdmin(ModelAdmin):

    list_display = (
        'vehicle',
        'event_type',
        'severity',
        'lat',
        'lng',
        'timestamp',
        'webhook_sent',
    )