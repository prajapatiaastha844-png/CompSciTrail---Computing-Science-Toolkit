from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify
from apps.curriculum.models import Category, LearningResource, ResourceProgress
from apps.curriculum.tagging import generate_resource_tags
from .models import AdminAuditLog

User = get_user_model()


@staff_member_required(login_url="web-login")
def admin_dashboard_view(request):
    """Full Django Admin Dashboard with Analytics Overview and CRUD management."""
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "create_category":
            name = request.POST.get("name", "").strip()
            description = request.POST.get("description", "").strip()
            if name:
                slug = slugify(name)
                if not Category.objects.filter(slug=slug).exists():
                    Category.objects.create(name=name, slug=slug, description=description)
                    AdminAuditLog.objects.create(
                        actor=request.user, action="CREATE_CATEGORY", target=slug
                    )
                    messages.success(request, f"Category '{name}' created.")
                else:
                    messages.error(request, f"Category '{name}' already exists.")
            return redirect("web-admin-panel")

        if action == "delete_category":
            cat = get_object_or_404(Category, pk=request.POST.get("category_id"))
            AdminAuditLog.objects.create(
                actor=request.user, action="DELETE_CATEGORY", target=cat.slug
            )
            cat.delete()
            messages.info(request, "Category deleted.")
            return redirect("web-admin-panel")

        if action == "create_resource":
            title = request.POST.get("title", "").strip()
            category_id = request.POST.get("category_id")
            resource_type = request.POST.get("resource_type", "tutorial")
            difficulty = request.POST.get("difficulty", "Beginner")
            summary = request.POST.get("summary", "").strip()
            content = request.POST.get("content", "").strip()
            video_url = request.POST.get("video_url", "").strip()
            external_url = request.POST.get("external_url", "").strip()
            pdf_file = request.FILES.get("pdf_file")

            if title and category_id and content:
                category = get_object_or_404(Category, pk=category_id)
                base_slug = slugify(title)
                slug = base_slug
                counter = 1
                while LearningResource.objects.filter(slug=slug).exists():
                    slug = f"{base_slug}-{counter}"
                    counter += 1
                tags = generate_resource_tags(
                    title=title,
                    summary=summary,
                    content=content,
                    category_name=category.name,
                )
                LearningResource.objects.create(
                    category=category,
                    title=title,
                    slug=slug,
                    resource_type=resource_type,
                    difficulty=difficulty,
                    summary=summary,
                    content=content,
                    pdf_file=pdf_file,
                    video_url=video_url,
                    external_url=external_url,
                    tags=tags,
                    created_by=request.user,
                )
                AdminAuditLog.objects.create(
                    actor=request.user,
                    action="CREATE_RESOURCE",
                    target=slug,
                    details=f"AI Tags: {', '.join(tags)}",
                )
                messages.success(
                    request, f"Resource '{title}' published with AI tags: {', '.join(tags)}"
                )
            return redirect("web-admin-panel")

        if action == "delete_resource":
            res = get_object_or_404(LearningResource, pk=request.POST.get("resource_id"))
            AdminAuditLog.objects.create(
                actor=request.user, action="DELETE_RESOURCE", target=res.slug
            )
            res.delete()
            messages.info(request, "Resource deleted.")
            return redirect("web-admin-panel")

        if action == "toggle_user":
            target_user = get_object_or_404(User, pk=request.POST.get("user_id"))
            if target_user != request.user:
                target_user.is_active = not target_user.is_active
                target_user.save(update_fields=["is_active"])
                AdminAuditLog.objects.create(
                    actor=request.user,
                    action="TOGGLE_USER",
                    target=target_user.username,
                    details=f"is_active={target_user.is_active}",
                )
                messages.success(
                    request, f"Updated status for '{target_user.username}'."
                )
            return redirect("web-admin-panel")

    context = {
        "students_count": User.objects.filter(is_staff=False).count(),
        "users_count": User.objects.count(),
        "categories_count": Category.objects.count(),
        "resources_count": LearningResource.objects.count(),
        "completions_count": ResourceProgress.objects.filter(completed=True).count(),
        "top_resources": LearningResource.objects.select_related("category").order_by("-view_count", "-created_at")[:5],
        "categories": Category.objects.all(),
        "resources": LearningResource.objects.select_related("category").all(),
        "users": User.objects.select_related("profile").order_by("id"),
        "audit_logs": AdminAuditLog.objects.select_related("actor")[:10],
    }
    return render(request, "web_admin/dashboard.html", context)


@staff_member_required(login_url="web-login")
def edit_resource_view(request, pk):
    """Edit an existing learning resource and regenerate AI tags."""
    resource = get_object_or_404(LearningResource, pk=pk)
    categories = Category.objects.all()

    if request.method == "POST":
        resource.title = request.POST.get("title", resource.title).strip()
        category_id = request.POST.get("category_id")
        if category_id:
            resource.category = get_object_or_404(Category, pk=category_id)
        resource.resource_type = request.POST.get("resource_type", resource.resource_type)
        resource.difficulty = request.POST.get("difficulty", resource.difficulty)
        resource.summary = request.POST.get("summary", "").strip()
        resource.content = request.POST.get("content", "").strip()
        resource.video_url = request.POST.get("video_url", "").strip()
        resource.external_url = request.POST.get("external_url", "").strip()
        if request.FILES.get("pdf_file"):
            resource.pdf_file = request.FILES["pdf_file"]
        resource.tags = generate_resource_tags(
            title=resource.title,
            summary=resource.summary,
            content=resource.content,
            category_name=resource.category.name,
        )
        resource.save()
        AdminAuditLog.objects.create(
            actor=request.user,
            action="EDIT_RESOURCE",
            target=resource.slug,
            details=f"AI Tags: {', '.join(resource.tags)}",
        )
        messages.success(request, f"Resource '{resource.title}' updated.")
        return redirect("web-admin-panel")

    return render(
        request,
        "web_admin/edit_resource.html",
        {"resource": resource, "categories": categories},
    )
