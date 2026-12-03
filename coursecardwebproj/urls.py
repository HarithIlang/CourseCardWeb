"""Main address list: /admin/ opens Django's admin site; every other address is found in coursecardwebapp/urls.py."""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('coursecardwebapp.urls')),
]