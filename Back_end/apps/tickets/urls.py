from django.urls import path

from . import views

urlpatterns = [
    path("ticket-types", views.ticket_types),
    path("time-slots", views.time_slots),
    path("tickets", views.tickets),
    path("tickets/lookup/otp", views.lookup_otp),
    path("tickets/lookup", views.lookup_verify),
    path("tickets/code/<str:code>", views.ticket_by_code),
    path("tickets/<str:code>/pay", views.ticket_pay),
    path("tickets/<str:code>/cancel", views.ticket_cancel),
    path("tickets/<str:code>/qr", views.ticket_qr),
    path("ticket-requests", views.ticket_requests),
]
