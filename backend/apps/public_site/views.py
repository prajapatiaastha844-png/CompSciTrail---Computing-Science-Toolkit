from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from apps.core.responses import success_response
from .models import Announcement
from .serializers import AnnouncementSerializer


class PublicOverviewView(APIView):
    """Returns public landing metadata and published announcements."""

    permission_classes = [AllowAny]

    def get(self, request):
        announcements = Announcement.objects.filter(is_published=True)[:5]
        return success_response(
            data={
                "project": "CompSciTrail - Computing Science Toolkit",
                "announcements": AnnouncementSerializer(announcements, many=True).data,
            },
            message="Public overview loaded",
        )
