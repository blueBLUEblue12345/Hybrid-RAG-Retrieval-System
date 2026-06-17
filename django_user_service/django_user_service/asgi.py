"""ASGI config for Django user service."""
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_user_service.settings")
application = get_asgi_application()
