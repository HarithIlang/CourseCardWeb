"""Admin site setup: lets courses, their meeting times and office hours be viewed and edited on Django's built-in admin page (/admin/)."""

from django.contrib import admin
from .models import Course, MeetingTime, OfficeHour

admin.site.register(Course)
admin.site.register(MeetingTime)
admin.site.register(OfficeHour)
