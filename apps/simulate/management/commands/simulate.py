# Python Modules
import asyncio
import math
import random
import time
import uuid
from datetime import datetime

# Channel Modules
from asgiref.sync import sync_to_async
from channels.layers import get_channel_layer

# Django Modules
from django.core.management.base import BaseCommand
from django.utils import timezone
import httpx

# Project Modules
from apps.simulate.models import Event, GPSPoint, Vehicle


ALMATY_CENTER = (43.2565, 76.9286)
CITY_RADIUS_DEG = 0.08     
GPS_INTERVAL_MIN = 2         
GPS_INTERVAL_MAX = 5
EVENTS_PER_MINUTE = 1.5        
WEBHOOK_URL = "https://webhook.site/1882fb0a-b630-42a3-863f-e8216017ce5e"  


SEVERITY_WEIGHTS = {
    "LOW": 0.5,
    "MEDIUM": 0.35,
    "CRITICAL": 0.15,
}

OFFLINE_TIMEOUT = 15


DRIVERS = [
    ("Алибек Джаксыбеков",   "777 AB 01"), ("Нурлан Сейткали",     "888 CD 02"),
    ("Дамир Ахметов",        "999 EF 03"), ("Серик Бекенов",       "111 GH 04"),
    ("Асет Нурмаганбетов",   "222 IJ 05"), ("Ерлан Кожахметов",    "333 KL 06"),
    ("Марат Оспанов",        "444 MN 07"), ("Тимур Сейтжанов",     "555 OP 08"),
    ("Бауыржан Абенов",      "666 QR 09"), ("Жанат Дюсенов",       "777 ST 10"),
    ("Руслан Нурсеитов",     "888 UV 11"), ("Айбек Жумабеков",     "999 WX 12"),
    ("Канат Мусаев",         "111 YZ 13"), ("Ринат Калиев",        "222 AA 14"),
    ("Олжас Бейсенов",       "333 BB 15"), ("Азамат Сарсенбаев",   "444 CC 16"),
    ("Нурсултан Карибаев",   "555 DD 17"), ("Берик Жакупов",       "666 EE 18"),
    ("Санжар Исмаилов",      "777 FF 19"), ("Арман Токтаров",      "888 GG 20"),
]


class VehicleState:
    def __init__(self, vehicle: Vehicle):
        self.vehicle = vehicle

        angle = random.uniform(0, 2 * math.pi)
        r = random.uniform(0, CITY_RADIUS_DEG)
        self.lat = ALMATY_CENTER[0] + r * math.sin(angle)
        self.lng = ALMATY_CENTER[1] + r * math.cos(angle)

        self.heading = random.uniform(0, 360)   
        self.speed = random.uniform(20, 70)    
        self.last_gps_at = 0.0                 

    def move(self):

        self.heading += random.uniform(-15, 15)
        self.heading %= 360


        self.speed = max(10, min(90, self.speed + random.uniform(-10, 10)))

        
        tik_seconds = random.uniform(GPS_INTERVAL_MIN, GPS_INTERVAL_MAX)
        distance_km = self.speed * tik_seconds / 3600
        distance_deg = distance_km / 111

        rad = math.radians(self.heading)
        self.lat += distance_deg * math.cos(rad)
        self.lng += distance_deg * math.sin(rad)


        for center, attr in [(ALMATY_CENTER[0], 'lat'), (ALMATY_CENTER[1], 'lng')]:
            val = getattr(self, attr)
            if abs(val - center) > CITY_RADIUS_DEG:

                self.heading = (self.heading + 180) % 360
                setattr(self, attr, center + (CITY_RADIUS_DEG - 0.001) * (1 if val > center else -1))

        return tik_seconds


class Command(BaseCommand):
    help = "Launches a fleet simulator"

    def handle(self, *args, **options):
        asyncio.run(self.run())

    async def run(self):
        self.stdout.write("Initializing machines...")
        vehicles = await self._init_vehicles()
        states = [VehicleState(v) for v in vehicles]
        self.stdout.write(f" {len(states)} machines are ready for simulation")

        channel_layer = get_channel_layer()

        tasks = [self._gps_loop(state, channel_layer) for state in states]
        tasks.append(self._event_loop(states, channel_layer))
        await asyncio.gather(*tasks)

    
    async def _gps_loop(self, state: VehicleState, channel_layer):
        while True:
            tik = state.move()
            await asyncio.sleep(tik)


            point = await sync_to_async(GPSPoint.objects.create)(
                vehicle=state.vehicle,
                lat=state.lat,
                lng=state.lng,
                speed=round(state.speed, 1),
                heading=round(state.heading, 1),
            )


            await sync_to_async(Vehicle.objects.filter(pk=state.vehicle.pk).update)(is_online=True)


            if channel_layer:
                await channel_layer.group_send("fleet", {
                    "type": "fleet.gps",
                    "payload": {
                        "type": "gps",
                        "vehicle_id": str(state.vehicle.device_id),
                        "license_plate": state.vehicle.license_plate,
                        "driver": state.vehicle.driver_name,
                        "lat": round(state.lat, 6),
                        "lng": round(state.lng, 6),
                        "speed": round(state.speed, 1),
                        "heading": round(state.heading, 1),
                        "timestamp": timezone.now().isoformat(),
                    }
                })

  

    async def _event_loop(self, states: list[VehicleState], channel_layer):
        event_types = list(Event.EventType.values)

        while True:

            avg_interval = 60 / EVENTS_PER_MINUTE
            await asyncio.sleep(random.uniform(avg_interval * 0.5, avg_interval * 1.5))


            state = random.choice(states)


            event_type = random.choice(event_types)
            severity = random.choices(
                list(SEVERITY_WEIGHTS.keys()),
                weights=list(SEVERITY_WEIGHTS.values()),
                k=1
            )[0]


            event = await sync_to_async(Event.objects.create)(
                vehicle=state.vehicle,
                event_type=event_type,
                severity=severity,
                lat=round(state.lat, 6),
                lng=round(state.lng, 6),
            )

            self.stdout.write(
                f" {severity:8} | {event_type:20} | {state.vehicle.license_plate}"
            )


            if channel_layer:
                await channel_layer.group_send("fleet", {
                    "type": "fleet.event",
                    "payload": {
                        "type": "event",
                        "event_id": event.pk,
                        "vehicle_id": str(state.vehicle.device_id),
                        "license_plate": state.vehicle.license_plate,
                        "driver": state.vehicle.driver_name,
                        "event_type": event_type,
                        "severity": severity,
                        "lat": round(state.lat, 6),
                        "lng": round(state.lng, 6),
                        "timestamp": event.timestamp.isoformat(),
                    }
                })

            if severity == "CRITICAL":
                await self._send_webhook(event, state)

    

    async def _send_webhook(self, event: Event, state: VehicleState):
        payload = {
            "event_id": event.pk,
            "vehicle": state.vehicle.license_plate,
            "driver": state.vehicle.driver_name,
            "event_type": event.event_type,
            "severity": event.severity,
            "lat": event.lat,
            "lng": event.lng,
            "timestamp": event.timestamp.isoformat(),
        }
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                r = await client.post(WEBHOOK_URL, json=payload)
                await sync_to_async(
                    Event.objects.filter(pk=event.pk).update
                )(webhook_sent=True)
                self.stdout.write(f"Webhook sent: {r.status_code}")
        except Exception as e:
            self.stdout.write(f"Webhook error: {e}")

   

    @sync_to_async
    def _init_vehicles(self):
        vehicles = list(Vehicle.objects.all())
        for driver_name, plate in DRIVERS:
            try:
                v, created = Vehicle.objects.get_or_create(
                    license_plate=plate,
                    defaults={
                        "driver_name": driver_name,
                        "device_id": str(uuid.uuid4()), 
                    }
                )
            except Exception:
                v = Vehicle.objects.get(license_plate=plate)
                vehicles.append(v)
        return vehicles