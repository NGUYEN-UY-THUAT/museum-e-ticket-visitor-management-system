from django.urls import path

from . import views

urlpatterns = [
    path("auth/login", views.login),
    path("auth/me", views.me),
    path("staff/checkins", views.checkins),
    path("staff/checkins/summary", views.checkin_summary),
    path("staff/groups", views.groups),
    path("staff/groups/<int:pk>", views.group_detail),
    path("staff/groups/<int:pk>/approve", views.group_approve),
    path("staff/groups/<int:pk>/reject", views.group_reject),
    path("staff/groups/<int:pk>/checkin", views.group_checkin),
    path("staff/tickets", views.staff_tickets),
    path("staff/tickets/<str:code>/pay", views.ticket_pay),
    path("staff/tickets/<str:code>/change", views.ticket_change),
    path("staff/tickets/<str:code>/cancel", views.ticket_cancel),
    path("staff/ticket-requests", views.ticket_requests),
    path("staff/ticket-requests/<int:pk>/approve", views.ticket_request_approve),
    path("staff/ticket-requests/<int:pk>/reject", views.ticket_request_reject),
    path("staff/event-registrations", views.event_registrations),
    path("staff/event-registrations/<int:pk>/undo-checkin", views.event_checkin_undo),
    path("staff/event-checkins", views.event_checkin),
]
