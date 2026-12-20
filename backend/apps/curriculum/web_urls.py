from django.urls import path
from .web_views import (
    resource_detail_view,
    toggle_bookmark_view,
    toggle_progress_view,
)

urlpatterns = [
    path("resources/<slug:slug>/", resource_detail_view, name="web-resource-detail"),
    path("resources/<slug:slug>/bookmark/", toggle_bookmark_view, name="web-resource-bookmark"),
    path("resources/<slug:slug>/complete/", toggle_progress_view, name="web-resource-complete"),
]
