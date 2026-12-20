from django.urls import path
from django.contrib.auth import views as auth_views
from .views import *

from django.urls import path

from . import views


urlpatterns = [
    path("", views.course_home, name="main"),
    path("learn/html/", views.base_html, name="html_lesson"),
    path("css/", views.css_part, name="css"),
    path("java_script/", views.js_part, name="js"),
    path("courses/<slug:course_slug>/", views.course_detail, name="course_detail"),
    path("themes/", views.themes, name="themes"),
    path("themes/<int:theme_id>/", views.theme_detail, name="theme_detail"),
]
