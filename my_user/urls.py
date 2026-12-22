from django.urls import path

from . import views


urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("progress/", views.progress, name="progress"),
    path("leaderboard/", views.leaderboard, name="leaderboard"),
    path(
        "progress/group/<int:group_id>/",
        views.group_progress,
        name="group_progress",
    ),
]
