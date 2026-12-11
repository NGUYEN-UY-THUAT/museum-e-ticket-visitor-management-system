from django.urls import path

from . import views

urlpatterns = [path("contact-messages", views.contact_messages)]
