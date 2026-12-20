from django.urls import path
from .views import PublicOverviewView

urlpatterns = [
    path("overview/", PublicOverviewView.as_view(), name="public-overview"),
]
