# core/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('healthz/', views.healthz, name='health_check'),
    path("", views.landing, name="landing"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("signup/", views.signup, name="signup"),
    path("profile/", views.profile, name="profile"),
    path("delete/<int:record_id>/", views.delete_record, name="delete_record"),
    path("export/pdf/", views.export_pdf, name="export_pdf"),
]