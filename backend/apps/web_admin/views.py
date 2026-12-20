from django.contrib.auth import get_user_model
from rest_framework.permissions import IsAdminUser
from rest_framework.views import APIView
from apps.core.responses import success_response
from apps.curriculum.models import Category, LearningResource, Topic, Track
from apps.public_site.models import Announcement
from .models import AdminAuditLog
from .serializers import AdminAuditLogSerializer

User = get_user_model()


class AdminDashboardSummaryView(APIView):
    """Returns summary counts for the Web Admin dashboard."""

    permission_classes = [IsAdminUser]

    def get(self, request):
        return success_response(
            data={
                "users_count": User.objects.count(),
                "categories_count": Category.objects.count(),
                "resources_count": LearningResource.objects.count(),
                "tracks_count": Track.objects.count(),
                "topics_count": Topic.objects.count(),
                "announcements_count": Announcement.objects.count(),
            },
            message="Web Admin dashboard summary loaded",
        )


class AdminAuditLogListView(APIView):
    """Lists recent Web Admin audit log entries."""

    permission_classes = [IsAdminUser]

    def get(self, request):
        logs = AdminAuditLog.objects.select_related("actor")[:20]
        return success_response(
            data=AdminAuditLogSerializer(logs, many=True).data,
            message="Audit logs loaded",
        )
