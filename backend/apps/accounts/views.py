from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.views import APIView
from apps.core.responses import error_response, success_response
from .models import UserProfile
from .serializers import (
    AccountUserSerializer,
    AdminUserUpdateSerializer,
    ChangePasswordSerializer,
    ProfileUpdateSerializer,
    RegisterSerializer,
)

User = get_user_model()


class RegisterView(APIView):
    """Registers a new student/learner account."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return success_response(
            data=AccountUserSerializer(user).data,
            message="Registration successful",
            status_code=status.HTTP_201_CREATED,
        )


class CurrentAccountView(APIView):
    """Retrieves or updates the currently authenticated user's profile."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return success_response(
            data=AccountUserSerializer(request.user).data,
            message="Account profile loaded",
        )

    def patch(self, request):
        serializer = ProfileUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return success_response(
            data=AccountUserSerializer(request.user).data,
            message="Profile updated",
        )


class ChangePasswordView(APIView):
    """Changes password for the authenticated user."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not request.user.check_password(serializer.validated_data["old_password"]):
            return error_response(
                message="Current password is incorrect.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password"])
        return success_response(message="Password updated successfully")


class AdminAccountListView(APIView):
    """Lists user accounts for the Web Admin panel."""

    permission_classes = [IsAdminUser]

    def get(self, request):
        users = User.objects.select_related("profile").order_by("id")
        return success_response(
            data=AccountUserSerializer(users, many=True).data,
            message="Accounts loaded",
        )


class AdminAccountDetailView(APIView):
    """Allows Web Admin to update user role or active/staff status."""

    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        target_user = get_object_or_404(User, pk=pk)
        serializer = AdminUserUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        if "is_active" in data:
            target_user.is_active = data["is_active"]
        if "is_staff" in data:
            target_user.is_staff = data["is_staff"]
        target_user.save()

        if "role" in data:
            profile, _ = UserProfile.objects.get_or_create(user=target_user)
            profile.role = data["role"]
            profile.save(update_fields=["role"])

        return success_response(
            data=AccountUserSerializer(target_user).data,
            message="User account updated",
        )
