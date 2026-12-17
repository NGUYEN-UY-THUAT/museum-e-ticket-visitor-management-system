from django.urls import path

from . import views

urlpatterns = [
    path("manager/statistics", views.statistics),
    path("manager/surveys", views.surveys),
    path("manager/survey-config", views.survey_config),
    path("manager/settings", views.site_settings),
    path("manager/users", views.users),
    path("manager/users/<int:pk>", views.user_detail),
    path("manager/users/<int:pk>/reset-password", views.user_reset_password),
]
