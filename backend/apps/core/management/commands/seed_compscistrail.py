"""Management command to seed starter data for CompSciTrail."""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from apps.accounts.models import UserProfile
from apps.curriculum.models import Category, LearningResource, Topic, Track
from apps.curriculum.tagging import generate_resource_tags
from apps.public_site.models import Announcement
from apps.web_admin.models import AdminAuditLog

User = get_user_model()


class Command(BaseCommand):
    help = "Seeds starter categories, tracks, learning resources, and demo users."

    def handle(self, *args, **options):
        admin_user, created = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@compscistrail.local", "is_staff": True, "is_superuser": True},
        )
        if created:
            admin_user.set_password("Admin@12345")
            admin_user.save()
        UserProfile.objects.get_or_create(user=admin_user, defaults={"role": "admin"})

        student_user, created = User.objects.get_or_create(
            username="student",
            defaults={"email": "student@compscistrail.local", "first_name": "Aarav"},
        )
        if created:
            student_user.set_password("Student@12345")
            student_user.save()
        UserProfile.objects.get_or_create(user=student_user, defaults={"role": "learner"})

        Announcement.objects.get_or_create(
            title="Welcome to CompSciTrail",
            defaults={
                "summary": "Explore structured Computer Science tutorials, categories, and AI-tagged resources.",
                "is_published": True,
            },
        )

        categories_data = [
            ("python-django", "Python & Django", "Backend web development with Python, Django, and DRF.", 1),
            ("algorithms-ds", "Algorithms & Data Structures", "Sorting, searching, recursion, trees, and Big-O complexity.", 2),
            ("databases-sql", "Databases & SQL", "Relational modeling, PostgreSQL queries, indexing, and ACID.", 3),
            ("web-apis", "Web & REST APIs", "Frontend React UI, HTTP endpoints, and JWT authentication.", 4),
        ]
        categories = {}
        for slug, name, desc, order in categories_data:
            cat, _ = Category.objects.get_or_create(
                slug=slug,
                defaults={"name": name, "description": desc, "order": order},
            )
            categories[slug] = cat

        track, _ = Track.objects.get_or_create(
            slug="cs-fundamentals",
            defaults={
                "title": "Computer Science Fundamentals",
                "description": "Step-by-step core CS path for learners.",
                "order": 1,
            },
        )
        Topic.objects.get_or_create(
            track=track, title="Binary Search & Divide and Conquer", defaults={"difficulty": "Beginner", "order": 1}
        )
        Topic.objects.get_or_create(
            track=track, title="REST APIs & JWT Security", defaults={"difficulty": "Intermediate", "order": 2}
        )

        resources_data = [
            (
                "getting-started-with-django-rest-framework",
                categories["python-django"],
                "Getting Started with Django REST Framework",
                "tutorial",
                "Beginner",
                "Learn how to build clean REST API endpoints using Django, DRF serializers, and ViewSets.",
                "Django REST Framework (DRF) simplifies building JSON APIs in Python. Start by defining your models, creating ModelSerializers, and exposing ViewSets through DefaultRouter.",
            ),
            (
                "binary-search-and-time-complexity",
                categories["algorithms-ds"],
                "Binary Search and Time Complexity",
                "guide",
                "Beginner",
                "Understand how Binary Search achieves O(log n) time complexity on sorted arrays.",
                "Binary Search is a classic divide and conquer algorithm. At each step, compare the middle element with the target and halve the search interval, giving O(log n) time complexity.",
            ),
            (
                "postgresql-indexing-and-normalization",
                categories["databases-sql"],
                "PostgreSQL Indexing and Normalization",
                "article",
                "Intermediate",
                "Design clean relational schemas and speed up SQL queries with B-tree indexes.",
                "Relational databases like PostgreSQL rely on normalization to reduce redundancy and indexes to accelerate WHERE and JOIN clauses while preserving ACID guarantees.",
            ),
            (
                "jwt-authentication-in-react-and-django",
                categories["web-apis"],
                "JWT Authentication in React and Django",
                "tutorial",
                "Intermediate",
                "Implement secure login, token refresh, and protected routes with SimpleJWT and React.",
                "JSON Web Tokens (JWT) allow stateless authentication between a React frontend and a Django REST API. Store tokens safely, attach Bearer headers, and refresh expired access tokens.",
            ),
        ]

        for slug, category, title, rtype, diff, summary, content in resources_data:
            tags = generate_resource_tags(title=title, summary=summary, content=content, category_name=category.name)
            LearningResource.objects.get_or_create(
                slug=slug,
                defaults={
                    "category": category,
                    "track": track,
                    "title": title,
                    "resource_type": rtype,
                    "difficulty": diff,
                    "summary": summary,
                    "content": content,
                    "tags": tags,
                    "is_published": True,
                    "created_by": admin_user,
                },
            )

        if not AdminAuditLog.objects.exists():
            AdminAuditLog.objects.create(
                actor=admin_user,
                action="SEED_STARTER_DATA",
                target="curriculum",
                details="Seeded initial categories, tracks, and AI-tagged learning resources.",
            )

        self.stdout.write(self.style.SUCCESS("CompSciTrail starter data seeded successfully."))
