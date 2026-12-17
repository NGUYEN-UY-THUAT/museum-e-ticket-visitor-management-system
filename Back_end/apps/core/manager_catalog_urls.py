from django.urls import path
from . import manager_catalog as views

urlpatterns = [
    path("manager/museums", views.museum_admin),
    path("manager/museums/<int:pk>", views.museum_admin),
    path("manager/ticket-types", views.ticket_type_admin),
    path("manager/ticket-types/<int:pk>", views.ticket_type_admin),
    path("manager/time-slots", views.slot_admin),
    path("manager/time-slots/<int:pk>", views.slot_admin),
]
