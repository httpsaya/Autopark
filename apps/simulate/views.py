# Python Modules
from typing import Any

# Django Modules
from django.shortcuts import render

# Project Modules
from .models import (
    Vehicle, 
    GPSPoint, 
    Event
)

# DRF Modules
from rest_framework.viewsets import ViewSet
from rest_framework.decorators import action
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse


class VehicleViewSet(ViewSet):

    @action(
        methods=['GET',]
    )
    def get_vehicles(
        self,
        request: DRFRequest,
        *args: tuple[Any, ...],
        **kwargs: dict[str, Any],
    ) -> DRFResponse:
        ...