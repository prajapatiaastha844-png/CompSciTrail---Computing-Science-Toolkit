from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from apps.curriculum.models import Track
from .models import AdminAuditLog

User = get_user_model()


class WebAdminTests(APITestCase):
    def setUp(self):
        self.learner = User.objects.create_user(username="learner1", password="Password123!")
        self.admin = User.objects.create_user(
            username="webadmin", password="Password123!", is_staff=True
        )
        Track.objects.create(slug="systems", title="Computer Systems", order=1)
        AdminAuditLog.objects.create(
            actor=self.admin, action="INIT_PANEL", target="web_admin", details="Starter initialized"
        )

    def test_dashboard_requires_staff_and_returns_counts(self):
        unauth = self.client.get(reverse("web-admin-dashboard"))
        self.assertEqual(unauth.status_code, status.HTTP_401_UNAUTHORIZED)

        self.client.force_authenticate(user=self.learner)
        forbidden = self.client.get(reverse("web-admin-dashboard"))
        self.assertEqual(forbidden.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.admin)
        resp = self.client.get(reverse("web-admin-dashboard"))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertTrue(resp.data["success"])
        self.assertEqual(resp.data["data"]["tracks_count"], 1)
        self.assertEqual(resp.data["data"]["users_count"], 2)

    def test_audit_logs_returns_entries_for_staff(self):
        self.client.force_authenticate(user=self.admin)
        resp = self.client.get(reverse("web-admin-audit-logs"))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data["data"]), 1)
        self.assertEqual(resp.data["data"][0]["action"], "INIT_PANEL")
