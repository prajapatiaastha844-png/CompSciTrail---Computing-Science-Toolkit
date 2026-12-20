from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Topic, Track

User = get_user_model()


class CurriculumTests(APITestCase):
    def test_list_tracks_and_topics(self):
        track = Track.objects.create(
            slug="algorithms",
            title="Algorithms & Data Structures",
            description="Core CS fundamentals",
            order=1,
        )
        Topic.objects.create(track=track, title="Binary Search", difficulty="Beginner", order=1)

        response = self.client.get(reverse("track-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["title"], "Algorithms & Data Structures")

    def test_track_create_requires_staff_permission(self):
        payload = {"slug": "databases", "title": "Databases", "order": 2}
        unauth = self.client.post(reverse("track-list"), payload, format="json")
        self.assertEqual(unauth.status_code, status.HTTP_401_UNAUTHORIZED)

        learner = User.objects.create_user(username="learner2", password="Password123!")
        self.client.force_authenticate(user=learner)
        forbidden = self.client.post(reverse("track-list"), payload, format="json")
        self.assertEqual(forbidden.status_code, status.HTTP_403_FORBIDDEN)

        admin = User.objects.create_user(username="staff2", password="Password123!", is_staff=True)
        self.client.force_authenticate(user=admin)
        created = self.client.post(reverse("track-list"), payload, format="json")
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        self.assertEqual(created.data["slug"], "databases")

    def test_categories_resources_and_ai_tagging(self):
        admin = User.objects.create_user(username="staff3", password="Password123!", is_staff=True)
        self.client.force_authenticate(user=admin)

        cat_resp = self.client.post(
            reverse("category-list"),
            {"name": "Python & Django", "description": "Web backend", "order": 1},
            format="json",
        )
        self.assertEqual(cat_resp.status_code, status.HTTP_201_CREATED)
        cat_id = cat_resp.data["id"]

        res_resp = self.client.post(
            reverse("resource-list"),
            {
                "category": cat_id,
                "title": "Building REST APIs with Django",
                "resource_type": "tutorial",
                "difficulty": "Beginner",
                "summary": "Create JSON endpoints in Python.",
                "content": "Use Django REST Framework serializers and JWT authentication.",
                "auto_tag": True,
            },
            format="json",
        )
        self.assertEqual(res_resp.status_code, status.HTTP_201_CREATED)
        self.assertTrue(len(res_resp.data["tags"]) > 0)
        self.assertIn("django", res_resp.data["tags"])

        # Filter by tag and search
        filtered = self.client.get(reverse("resource-list"), {"tag": "django", "search": "REST"})
        self.assertEqual(filtered.status_code, status.HTTP_200_OK)
        self.assertEqual(filtered.data["count"], 1)

        # Auto-tag preview endpoint
        preview = self.client.post(
            reverse("resource-auto-tag"),
            {"title": "PostgreSQL Indexing", "content": "SQL B-tree index in PostgreSQL"},
            format="json",
        )
        self.assertEqual(preview.status_code, status.HTTP_200_OK)
        self.assertIn("databases", preview.data["data"]["tags"])

    def test_bookmark_progress_view_count_and_ai_recommendations(self):
        from .models import Bookmark, Category, LearningResource, ResourceProgress
        from .tagging import recommend_related_resources

        student = User.objects.create_user(username="student99", password="Password123!")
        cat = Category.objects.create(slug="python", name="Python", order=1)
        r1 = LearningResource.objects.create(
            category=cat,
            title="Python Loops",
            slug="python-loops",
            difficulty="Beginner",
            content="Learn for loops and while loops in Python.",
            tags=["python", "algorithms"],
        )
        r2 = LearningResource.objects.create(
            category=cat,
            title="Python Functions",
            slug="python-functions",
            difficulty="Intermediate",
            content="Learn recursion and functions in Python.",
            tags=["python", "recursion"],
        )

        # AI recommendation ranks r2 based on shared tag 'python' and category
        recs = recommend_related_resources(r1, [r1, r2])
        self.assertEqual(len(recs), 1)
        self.assertEqual(recs[0].slug, "python-functions")

        # Detail view increments view_count and renders AI recommendations
        detail = self.client.get(reverse("web-resource-detail", args=[r1.slug]))
        self.assertEqual(detail.status_code, status.HTTP_200_OK)
        self.assertContains(detail, "AI-Recommended Next Tutorials")
        r1.refresh_from_db()
        self.assertEqual(r1.view_count, 1)

        # Bookmark and progress toggle
        self.client.force_login(student)
        self.client.post(reverse("web-resource-bookmark", args=[r1.slug]))
        self.assertTrue(Bookmark.objects.filter(user=student, resource=r1).exists())

        self.client.post(reverse("web-resource-complete", args=[r1.slug]))
        self.assertTrue(ResourceProgress.objects.filter(user=student, resource=r1, completed=True).exists())
