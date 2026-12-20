from django.db.models import Q
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from apps.core.permissions import IsAdminOrReadOnly
from apps.core.responses import success_response
from .models import Category, LearningResource, Topic, Track
from .serializers import (
    CategorySerializer,
    LearningResourceSerializer,
    TopicSerializer,
    TrackSerializer,
)
from .tagging import generate_resource_tags


class TrackViewSet(viewsets.ModelViewSet):
    """Read-only for learners, writable for staff."""

    queryset = Track.objects.prefetch_related("topics").all()
    serializer_class = TrackSerializer
    permission_classes = [IsAdminOrReadOnly]


class TopicViewSet(viewsets.ModelViewSet):
    """Read-only for learners, writable for staff."""

    queryset = Topic.objects.select_related("track").all()
    serializer_class = TopicSerializer
    permission_classes = [IsAdminOrReadOnly]


class CategoryViewSet(viewsets.ModelViewSet):
    """Manages learning categories."""

    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]


class LearningResourceViewSet(viewsets.ModelViewSet):
    """Lists, searches, filters, and manages learning resources with AI tagging."""

    serializer_class = LearningResourceSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        qs = LearningResource.objects.select_related("category", "track").all()
        if not (self.request.user and self.request.user.is_staff):
            qs = qs.filter(is_published=True)

        category = self.request.query_params.get("category")
        difficulty = self.request.query_params.get("difficulty")
        tag = self.request.query_params.get("tag")
        search = self.request.query_params.get("search")

        if category:
            qs = qs.filter(Q(category__slug=category) | Q(category_id=category) if category.isdigit() else Q(category__slug=category))
        if difficulty:
            qs = qs.filter(difficulty__iexact=difficulty)
        if search:
            qs = qs.filter(
                Q(title__icontains=search)
                | Q(summary__icontains=search)
                | Q(content__icontains=search)
            )
        if tag:
            tag_lower = tag.strip().lower()
            matching_ids = [
                item.id for item in qs if any(t.lower() == tag_lower for t in (item.tags or []))
            ]
            qs = qs.filter(id__in=matching_ids)
        return qs

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user if self.request.user.is_authenticated else None)

    @action(detail=False, methods=["post"], url_path="auto-tag", permission_classes=[IsAuthenticated])
    def auto_tag(self, request):
        """Generates AI-based tags for provided resource text without saving."""
        tags = generate_resource_tags(
            title=request.data.get("title", ""),
            summary=request.data.get("summary", ""),
            content=request.data.get("content", ""),
            category_name=request.data.get("category_name", ""),
        )
        return success_response(data={"tags": tags}, message="AI tags generated")
