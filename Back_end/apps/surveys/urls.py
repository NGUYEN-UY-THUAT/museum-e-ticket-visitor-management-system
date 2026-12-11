from django.urls import path

from . import views

urlpatterns = [
    path("surveys", views.surveys),
    path("survey-config", views.survey_config),
]
