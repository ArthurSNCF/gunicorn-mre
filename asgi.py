"""
Minimal Django ASGI application.

Routing:
  http://host/health/  → HealthView (psycopg pool)

Usage:
  gunicorn asgi:application --worker-class asgi --workers N
"""

import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")

import django

django.setup()

from django.core.asgi import get_asgi_application

application = get_asgi_application()
