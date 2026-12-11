from django.urls import path

from . import views

urlpatterns = [
    path("museums", views.museum_list),
    path("museums/stats", views.museum_stats),
    path("museums/<int:pk>", views.museum_detail),
]
