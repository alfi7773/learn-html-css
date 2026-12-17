from django.urls import path
from django.contrib.auth import views as auth_views
from .views import *

urlpatterns = [
    path('', base_html, name='main'),
    path('css/', css_part, name='css'),
    path('themes/', themes, name='themes'),
]
