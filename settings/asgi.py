# Django Modules
import os
from django.core.asgi import get_asgi_application

# Project Modules
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'settings.settings') 
# from apps.notifications.websocket.routing import ws_urlpatterns

# Channel Modules
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack


application = ProtocolTypeRouter({
    'http': get_asgi_application(),
    # 'websocket': AuthMiddlewareStack(
    #     URLRouter(ws_urlpatterns)
    # ),
})