"""Admin site setup for the CourseCard app.

Registers the Course model so courses can be viewed and edited in Django's built-in admin page.
"""

from django.contrib import admin
from .models import Course

admin.site.register(Course)