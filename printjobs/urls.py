from django.urls import path

from . import views

app_name = "printjobs"
urlpatterns = [
    path("", views.job_list, name="list"),
    path("informationen/bearbeiten/", views.edit_community_notice, name="notice_edit"),
    path("wuensche/neu/", views.job_create, name="create"),
    path("wuensche/<int:pk>/", views.job_detail, name="detail"),
    path("wuensche/<int:pk>/bearbeiten/", views.job_edit, name="edit"),
    path("wuensche/<int:pk>/loeschen/", views.job_delete, name="delete"),
    path("wuensche/<int:pk>/status/", views.job_status, name="status"),
]
