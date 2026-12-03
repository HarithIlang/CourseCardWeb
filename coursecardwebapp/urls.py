"""Web addresses for the CourseCard app.

Connects each address (like /signup/ or /login/) to the view that builds that page,
and gives each one a name that links and redirects can use.
"""

from django.urls import path
from . import views
# Django's built-in log in and log out views
from django.contrib.auth import views as auth_views

# Each path connects a web address to a view function.
# The name is used by links and redirects so the address only has to be written once.
urlpatterns = [
    path('', views.home, name='home'),
    path('today/', views.today_page, name='today'),
    path('signup/', views.signup_page, name='signup'),

    # Log in page: Django's built-in LoginView, shown with our own login.html template
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),

    # Log out: Django's built-in LogoutView, which only accepts a button press (POST), not a plain link
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Course pages: list, details, edit and delete
    path('courses/', views.courses_page, name='courses'),
    path('courses/<int:course_id>/', views.course_details_page, name='course_details'),
    path('courses/<int:course_id>/edit/', views.course_edit_page, name='course_edit'),
    path('courses/<int:course_id>/delete/', views.course_delete, name='course_delete'),

    path('calendar/', views.calendar_page, name='calendar'),
]