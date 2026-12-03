"""Admin site setup: lets courses be viewed and edited on Django's built-in admin page (/admin/)."""

from django.contrib import admin
from .models import Course

admin.site.register(Course)