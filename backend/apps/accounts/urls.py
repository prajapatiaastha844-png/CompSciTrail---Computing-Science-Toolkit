from django.urls import path
from .views import (
    AdminAccountDetailView,
    AdminAccountListView,
    ChangePasswordView,
    CurrentAccountView,
    RegisterView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="account-register"),
    path("me/", CurrentAccountView.as_view(), name="account-me"),
    path("change-password/", ChangePasswordView.as_view(), name="account-change-password"),
    path("users/", AdminAccountListView.as_view(), name="account-user-list"),
    path("users/<int:pk>/", AdminAccountDetailView.as_view(), name="account-user-detail"),
]
