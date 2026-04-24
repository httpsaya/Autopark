# Django Modules
from django.urls import path

# Project Modules
from .consumers import FleetConsumer

ws_urlpatterns = [
    path('', FleetConsumer.as_asgi()),
]
