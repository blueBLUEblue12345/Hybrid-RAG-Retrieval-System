"""WSGI config for Django user service."""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_user_service.settings")
application = get_wsgi_application()
