from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path("anmelden/", views.family_login, name="login"),
    path("admin-anmelden/", views.AdminLoginView.as_view(), name="admin_login"),
    path("abmelden/", views.sign_out, name="logout"),
    path("registrieren/", RedirectView.as_view(pattern_name="login", permanent=False)),
]
