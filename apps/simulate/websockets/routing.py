# Django Modules
from django.urls import path

# Project Modules
from .consumers import FleetConsumer

ws_urlpatterns = [
    path('ws/fleet/', FleetConsumer.as_asgi()),
]
