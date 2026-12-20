from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from .models import Bookmark, LearningResource, ResourceProgress
from .tagging import recommend_related_resources


def resource_detail_view(request, slug):
    """Displays multi-format resource, bookmark/progress controls, and AI recommendations."""
    resource = get_object_or_404(
        LearningResource.objects.select_related("category", "track"),
        slug=slug,
        is_published=True,
    )
    LearningResource.objects.filter(pk=resource.pk).update(view_count=F("view_count") + 1)
    resource.refresh_from_db(fields=["view_count"])

    candidates = LearningResource.objects.select_related("category").filter(is_published=True)
    recommended = recommend_related_resources(resource, candidates, limit=4)

    is_bookmarked = False
    is_completed = False
    if request.user.is_authenticated:
        is_bookmarked = Bookmark.objects.filter(user=request.user, resource=resource).exists()
        is_completed = ResourceProgress.objects.filter(
            user=request.user, resource=resource, completed=True
        ).exists()

    return render(
        request,
        "curriculum/resource_detail.html",
        {
            "resource": resource,
            "recommended_resources": recommended,
            "is_bookmarked": is_bookmarked,
            "is_completed": is_completed,
            "embed_video_url": resource.get_embed_video_url(),
        },
    )


@login_required
def toggle_bookmark_view(request, slug):
    """Toggles a bookmark for later revision."""
    resource = get_object_or_404(LearningResource, slug=slug, is_published=True)
    if request.method == "POST":
        existing = Bookmark.objects.filter(user=request.user, resource=resource)
        if existing.exists():
            existing.delete()
            messages.info(request, "Removed from your saved bookmarks.")
        else:
            Bookmark.objects.create(user=request.user, resource=resource)
            messages.success(request, "Saved to your bookmarks for later revision.")
    return redirect("web-resource-detail", slug=slug)


@login_required
def toggle_progress_view(request, slug):
    """Marks or unmarks a learning resource as completed."""
    resource = get_object_or_404(LearningResource, slug=slug, is_published=True)
    if request.method == "POST":
        progress, created = ResourceProgress.objects.get_or_create(
            user=request.user, resource=resource, defaults={"completed": True}
        )
        if not created:
            progress.completed = not progress.completed
            progress.save(update_fields=["completed"])
        if progress.completed:
            messages.success(request, "Marked as completed! Great job.")
        else:
            messages.info(request, "Marked as in progress.")
    return redirect("web-resource-detail", slug=slug)
