# Django Modules
import json

# Channel Modules
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async

# Project Modules
from apps.simulate.models import Vehicle, GPSPoint

class FleetConsumer(AsyncWebsocketConsumer):
    GROUP = "fleet"

    async def connect(self):
        await self.channel_layer.group_add(self.GROUP, self.channel_name)
        await self.accept()

        @sync_to_async
        def get_snapshot():
            result = []
            for v in Vehicle.objects.filter(is_online=True):
                pt = v.gps_points.first()
                if pt:
                    result.append({
                        "type": "gps",
                        "vehicle_id": str(v.device_id),
                        "license_plate": v.license_plate,
                        "driver": v.driver_name,
                        "lat": pt.lat, 
                        "lng": pt.lng,
                        "speed": pt.speed, 
                        "heading": pt.heading,
                        "timestamp": pt.timestamp.isoformat(),
                    })
            return result

        snapshot = await get_snapshot()
        await self.send(text_data=json.dumps({"type": "snapshot", "vehicles": snapshot}))

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.GROUP, self.channel_name)

    async def fleet_gps(self, event):
        await self.send(text_data=json.dumps(event["payload"]))

    async def fleet_event(self, event):
        await self.send(text_data=json.dumps(event["payload"]))