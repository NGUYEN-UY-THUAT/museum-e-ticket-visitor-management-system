from django.urls import path

from . import views

urlpatterns = [
    path("events", views.event_list),
    path("events/<int:pk>", views.event_detail),
    path("event-registrations", views.register),
    path("event-registrations/<str:code>", views.registration_detail),
    path("event-registrations/<str:code>/cancel", views.registration_cancel),
    path("event-registrations/<str:code>/qr", views.registration_qr),
]
