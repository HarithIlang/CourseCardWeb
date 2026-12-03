"""ASGI entry point: the `application` object that an async web server uses to run the site."""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coursecardwebproj.settings')   # which settings file to use
application = get_asgi_application()
