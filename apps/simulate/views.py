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
from .serializers import (
    GPSPointSerializer, 
    EventSeializer,
    VehicleSerializer
)

# DRF Modules
from rest_framework.viewsets import ViewSet
from rest_framework.decorators import action
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.status import HTTP_200_OK
from rest_framework.permissions import AllowAny


class GPSPointViewSet(ViewSet):

    @action(
        methods=['GET',],
        url_name='get',
        url_path='get',
        detail=False,
        permission_classes = [AllowAny, ],
    )
    def get_gps(
        self,
        request: DRFRequest,
        *args: tuple[Any, ...],
        **kwargs: dict[str, Any],
    ) -> DRFResponse:
        
        data = GPSPoint.objects.all()

        serializer:GPSPointSerializer = GPSPointSerializer(
            data,
            many=True,
            context={'request': request}
        )

        return DRFResponse(
            data=serializer.data,
            status=HTTP_200_OK
        )
    

class EventViewSet(ViewSet):
    
    @action(
        methods=['GET',],
        url_name='get',
        url_path='get',
        detail=False,
        permission_classes=[AllowAny,],
    )
    def get_event(
        self, 
        request: DRFRequest,
        *args: tuple[Any, ...],
        **kwargs: dict[str, Any],
    ) -> DRFResponse:
        
        data = Event.objects.all()

        serializer: EventSeializer = EventSeializer(
            data,
            many=True,
            context={'request': request}
        )

        return DRFResponse(
            data=serializer.data,
            status=HTTP_200_OK
        )


class VehicleViewSet(ViewSet):
    
    @action(
        methods=['GET',],
        url_name='get',
        url_path='get',
        detail=False,
        permission_classes=[AllowAny,],
    )
    def get_vehicle(
        self, 
        request: DRFRequest,
        *args: tuple[Any, ...],
        **kwargs: dict[str, Any],
    ) -> DRFResponse:
        
        data = Vehicle.objects.all()

        serializer: VehicleSerializer = VehicleSerializer(
            data,
            many=True,
            context={'request': request}
        )

        return DRFResponse(
            data=serializer.data,
            status=HTTP_200_OK
        )