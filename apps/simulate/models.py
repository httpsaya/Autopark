# Django Modules
from django.db.models import (
    Model,
    CharField,
    BooleanField,
    ForeignKey,
    CASCADE,
    FloatField,
    DateTimeField,
    Index,
    UUIDField,
    TextChoices,
)
import uuid



class Vehicle(Model):

    DEVICE_MAX_LENGTH = 50
    DRIVER_NAME_MAX_LENGTH = 100
    LICENSE_MAX_LENGTH = 20

    device_id = UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )
    driver_name = CharField(
        max_length=DRIVER_NAME_MAX_LENGTH
    )
    license_plate = CharField(
        max_length=LICENSE_MAX_LENGTH
    )
    is_online = BooleanField(
        default=False
    )

    def __str__(self):
        return f"{self.license_plate} ({self.driver_name})"


class GPSPoint(Model):

    vehicle = ForeignKey(
        Vehicle, 
        on_delete=CASCADE, 
        related_name='gps_points'
    )
    lat = FloatField()
    lng = FloatField()
    speed = FloatField()   
    heading = FloatField() 
    timestamp = DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['-timestamp']
        indexes = [Index(fields=['vehicle', '-timestamp'])]


class Event(Model):

    EVENT_TYPE_MAX_LENGTH = 30
    SEVERITY_MAX_LENGTH = 10

    class EventType(TextChoices):
        DROWSINESS         = 'DROWSINESS',         'dworsiness'
        SPEEDING           = 'SPEEDING',           'speeding'
        HARSH_BRAKING      = 'HARSH_BRAKING',      'harsh_breaking'
        COLLISION_WARNING  = 'COLLISION_WARNING',  'collinsion_warning'

    class Severity(TextChoices):
        LOW      = 'LOW',      'low'
        MEDIUM   = 'MEDIUM',   'medium'
        CRITICAL = 'CRITICAL', 'critical'

    vehicle=ForeignKey(
        Vehicle, 
        on_delete=CASCADE, 
        related_name='events'
    )
    event_type=CharField(
        max_length=EVENT_TYPE_MAX_LENGTH, 
        choices=EventType.choices
    )
    severity=CharField(
        max_length=SEVERITY_MAX_LENGTH, 
        choices=Severity.choices
    )
    lat=FloatField()
    lng=FloatField()
    timestamp=DateTimeField(
        auto_now_add=True
    )
    webhook_sent=BooleanField(
        default=False
    )

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            Index(fields=['vehicle', '-timestamp']),
            Index(fields=['severity']),
            Index(fields=['event_type']),
        ]