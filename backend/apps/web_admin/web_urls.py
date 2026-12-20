from django.urls import path
from .web_views import admin_dashboard_view, edit_resource_view

urlpatterns = [
    path("", admin_dashboard_view, name="web-admin-panel"),
    path("resources/<int:pk>/edit/", edit_resource_view, name="web-admin-edit-resource"),
]
