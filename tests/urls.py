
from django.urls import path
from . import views

urlpatterns = [
    path('test/', views.home, name='tests'),
    path('level/<int:level_id>/', views.test, name='levels'),
    path('result/<int:result_id>/', views.result, name='result'),
]


# from django.urls import path
# from .views import home, test, result

# urlpatterns = [
#     path("", home, name="home"),
#     path("test/<int:level_id>/", test, name="test"),
#     path("result/<int:level_id>/", result, name="result"),
# ]