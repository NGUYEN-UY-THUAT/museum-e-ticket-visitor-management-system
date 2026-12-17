from django.urls import path
from . import manager_views as views

urlpatterns = [
    path("manager/events", views.event_list),
    path("manager/events/<int:pk>", views.event_detail),
    path("manager/event-registrations", views.registrations),
]
