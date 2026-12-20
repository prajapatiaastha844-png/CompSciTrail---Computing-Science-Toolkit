from django.urls import path
from .web_views import home_view

urlpatterns = [
    path("", home_view, name="web-home"),
]
