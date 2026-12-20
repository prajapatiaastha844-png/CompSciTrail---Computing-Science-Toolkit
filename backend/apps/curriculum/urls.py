from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    CategoryViewSet,
    LearningResourceViewSet,
    TopicViewSet,
    TrackViewSet,
)

router = DefaultRouter()
router.register(r"tracks", TrackViewSet, basename="track")
router.register(r"topics", TopicViewSet, basename="topic")
router.register(r"categories", CategoryViewSet, basename="category")
router.register(r"resources", LearningResourceViewSet, basename="resource")

urlpatterns = [
    path("", include(router.urls)),
]
