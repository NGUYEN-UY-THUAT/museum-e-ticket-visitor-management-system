from django.urls import path

from . import views

urlpatterns = [
    path("customers/register", views.register),
    path("customers/login", views.login),
    path("customers/google", views.google),
    path("customers/forgot-password", views.forgot_password),
    path("customers/reset-password", views.reset_password),
    path("customers/me", views.me),
    path("customers/me/password", views.change_password),
    path("customers/me/tickets", views.my_tickets),
]
