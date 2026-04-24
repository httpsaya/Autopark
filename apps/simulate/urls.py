# Django Modules
from django.urls import path, include

# DRF Modules
from rest_framework.routers import DefaultRouter

# Project Modules
from .views import GPSPointViewSet, VehicleViewSet, EventViewSet

router: DefaultRouter = DefaultRouter()

router.register(
    prefix="gps",
    viewset=GPSPointViewSet,
    basename='gps'
)
router.register(
    prefix="vehicle",
    viewset=VehicleViewSet,
    basename='vehicle'
)
router.register(
    prefix="event",
    viewset=EventViewSet,
    basename='event'
)

urlpatterns = [
    path('', include(router.urls)),
]
