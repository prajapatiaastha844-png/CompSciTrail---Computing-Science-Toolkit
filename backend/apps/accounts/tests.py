from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import UserProfile

User = get_user_model()


class AccountsTests(APITestCase):
    def setUp(self):
        self.learner = User.objects.create_user(username="learner1", password="Password123!")
        UserProfile.objects.create(user=self.learner, role="learner")
        self.admin = User.objects.create_user(
            username="webadmin", password="Password123!", is_staff=True
        )
        UserProfile.objects.create(user=self.admin, role="admin")

    def test_current_account_requires_auth_and_returns_profile(self):
        unauth = self.client.get(reverse("account-me"))
        self.assertEqual(unauth.status_code, status.HTTP_401_UNAUTHORIZED)

        self.client.force_authenticate(user=self.learner)
        resp = self.client.get(reverse("account-me"))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertTrue(resp.data["success"])
        self.assertEqual(resp.data["data"]["username"], "learner1")
        self.assertEqual(resp.data["data"]["role"], "learner")

    def test_admin_account_list_requires_staff(self):
        self.client.force_authenticate(user=self.learner)
        forbidden = self.client.get(reverse("account-user-list"))
        self.assertEqual(forbidden.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.admin)
        resp = self.client.get(reverse("account-user-list"))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data["data"]), 2)

    def test_jwt_login_success_refresh_and_invalid_credentials(self):
        bad_login = self.client.post(
            reverse("token_obtain_pair"),
            {"username": "learner1", "password": "WrongPassword!"},
            format="json",
        )
        self.assertEqual(bad_login.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(bad_login.data["success"])

        good_login = self.client.post(
            reverse("token_obtain_pair"),
            {"username": "learner1", "password": "Password123!"},
            format="json",
        )
        self.assertEqual(good_login.status_code, status.HTTP_200_OK)
        self.assertIn("access", good_login.data)
        self.assertIn("refresh", good_login.data)

        refresh_resp = self.client.post(
            reverse("token_refresh"),
            {"refresh": good_login.data["refresh"]},
            format="json",
        )
        self.assertEqual(refresh_resp.status_code, status.HTTP_200_OK)
        self.assertIn("access", refresh_resp.data)

    def test_register_profile_update_and_change_password(self):
        reg = self.client.post(
            reverse("account-register"),
            {
                "username": "newstudent",
                "email": "new@compscistrail.local",
                "first_name": "Riya",
                "password": "StrongPassword99!",
            },
            format="json",
        )
        self.assertEqual(reg.status_code, status.HTTP_201_CREATED)
        self.assertEqual(reg.data["data"]["role"], "learner")

        user = User.objects.get(username="newstudent")
        self.client.force_authenticate(user=user)

        patch_resp = self.client.patch(
            reverse("account-me"),
            {"last_name": "Sharma"},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.data["data"]["last_name"], "Sharma")

        bad_pw = self.client.post(
            reverse("account-change-password"),
            {"old_password": "Wrong!", "new_password": "AnotherStrongPassword1!"},
            format="json",
        )
        self.assertEqual(bad_pw.status_code, status.HTTP_400_BAD_REQUEST)

        good_pw = self.client.post(
            reverse("account-change-password"),
            {"old_password": "StrongPassword99!", "new_password": "AnotherStrongPassword1!"},
            format="json",
        )
        self.assertEqual(good_pw.status_code, status.HTTP_200_OK)
