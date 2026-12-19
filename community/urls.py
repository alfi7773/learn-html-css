from django.urls import path

from . import views


app_name = "community"

urlpatterns = [
    path("", views.feed, name="feed"),
    path("<int:post_id>/", views.thread, name="thread"),
    path("<int:post_id>/image/", views.post_image, name="image"),
]
