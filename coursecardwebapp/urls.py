"""Web addresses for the CourseCard app: each path connects an address (like /signup/) to the view for it."""

from django.urls import path
from . import views
from django.contrib.auth import views as auth_views   # Django's built-in log in and log out views
from django.views.generic import TemplateView   # built-in view that just shows a template, no Python function needed

# name= is what links and redirects use, so each address is written only once
urlpatterns = [
    path('', views.home_page, name='home'),
    path('today/', views.today_page, name='today'),
    path('signup/', views.signup_page, name='signup'),

    # Log in page: Django's built-in LoginView with our login.html.
    # redirect_authenticated_user=True sends students who are already logged in to Today
    path('login/', auth_views.LoginView.as_view(template_name='login.html', redirect_authenticated_user=True),
         name='login'),

    # Log out: Django's built-in LogoutView, which only accepts a button press (POST), not a plain link
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Forgot password: not built yet, so it only shows a "Coming soon" page
    path('forgot-password/', TemplateView.as_view(template_name='forgot_password.html'), name='forgot_password'),

    # Course pages: list, details, edit and delete
    path('courses/', views.courses_page, name='courses'),
    path('courses/<int:course_id>/', views.course_details_page, name='course_details'),
    path('courses/<int:course_id>/edit/', views.course_edit_page, name='course_edit'),
    path('courses/<int:course_id>/delete/', views.course_delete, name='course_delete'),

    path('calendar/', views.calendar_page, name='calendar'),
]