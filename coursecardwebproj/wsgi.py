"""WSGI entry point: the `application` object that a web server uses to run the site."""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coursecardwebproj.settings')   # which settings file to use
application = get_wsgi_application()
