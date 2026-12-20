from django.urls import path

from . import views

urlpatterns = [
    path("", views.pet_home, name="pet_home"),
    path("create/", views.pet_create, name="pet_create"),
    path("create/save/", views.pet_create_save, name="pet_create_save"),
    path("buy/", views.pet_buy, name="pet_buy"),
    path("equip/", views.pet_equip, name="pet_equip"),
    path("dragon/", views.pet_dragon, name="pet_dragon"),
]
