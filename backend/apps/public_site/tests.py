from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Announcement


class PublicSiteTests(APITestCase):
    def test_public_overview_returns_published_announcements(self):
        Announcement.objects.create(title="Welcome", summary="Starter ready", is_published=True)
        Announcement.objects.create(title="Draft", summary="Hidden", is_published=False)

        response = self.client.get(reverse("public-overview"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertEqual(len(response.data["data"]["announcements"]), 1)
        self.assertEqual(response.data["data"]["announcements"][0]["title"], "Welcome")

    def test_django_web_pages_render(self):
        home = self.client.get(reverse("web-home"))
        self.assertEqual(home.status_code, status.HTTP_200_OK)
        self.assertContains(home, "CompSciTrail")

        login_page = self.client.get(reverse("web-login"))
        self.assertEqual(login_page.status_code, status.HTTP_200_OK)

        register_page = self.client.get(reverse("web-register"))
        self.assertEqual(register_page.status_code, status.HTTP_200_OK)

        logout_page = self.client.get(reverse("web-logout"))
        self.assertEqual(logout_page.status_code, status.HTTP_200_OK)
        self.assertContains(logout_page, "You Have Been Signed Out")
