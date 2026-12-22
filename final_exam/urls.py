from django.urls import path

from . import views

app_name = "final_exam"

urlpatterns = [
    path("", views.exam_list, name="list"),
    path("<int:exam_id>/", views.exam_page, name="page"),
]
