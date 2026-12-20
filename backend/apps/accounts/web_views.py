from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from apps.curriculum.models import Bookmark, ResourceProgress
from .models import UserProfile

User = get_user_model()


def login_view(request):
    """Django session login view."""
    if request.user.is_authenticated:
        return redirect("web-home")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect(request.GET.get("next") or "web-home")
        messages.error(request, "Invalid username or password.")

    return render(request, "accounts/login.html")


def register_view(request):
    """Student registration view."""
    if request.user.is_authenticated:
        return redirect("web-home")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        first_name = request.POST.get("first_name", "").strip()
        password = request.POST.get("password", "")

        if not username or not password:
            messages.error(request, "Username and password are required.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Username is already taken.")
        else:
            try:
                validate_password(password)
                user = User.objects.create_user(
                    username=username, email=email, first_name=first_name, password=password
                )
                UserProfile.objects.create(user=user, role="learner")
                login(request, user)
                messages.success(request, "Account created successfully!")
                return redirect("web-home")
            except ValidationError as exc:
                for err in exc.messages:
                    messages.error(request, err)

    return render(request, "accounts/register.html")


def logout_view(request):
    """Logs out the user on POST and renders a dedicated Logout page."""
    if request.method == "POST":
        logout(request)
        messages.info(request, "You have been signed out.")
        return render(request, "accounts/logout.html")
    return render(request, "accounts/logout.html")


@login_required
def profile_view(request):
    """User profile and password management view."""
    pw_form = PasswordChangeForm(request.user)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "update_profile":
            request.user.email = request.POST.get("email", "").strip()
            request.user.first_name = request.POST.get("first_name", "").strip()
            request.user.last_name = request.POST.get("last_name", "").strip()
            request.user.save(update_fields=["email", "first_name", "last_name"])
            messages.success(request, "Profile updated.")
            return redirect("web-profile")
        elif action == "change_password":
            pw_form = PasswordChangeForm(request.user, request.POST)
            if pw_form.is_valid():
                user = pw_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Password changed successfully.")
                return redirect("web-profile")
            for errs in pw_form.errors.values():
                for err in errs:
                    messages.error(request, err)

    bookmarks = Bookmark.objects.select_related("resource", "resource__category").filter(user=request.user)
    completed_items = ResourceProgress.objects.select_related("resource", "resource__category").filter(
        user=request.user, completed=True
    )
    return render(
        request,
        "accounts/profile.html",
        {
            "pw_form": pw_form,
            "bookmarks": bookmarks,
            "completed_items": completed_items,
        },
    )
