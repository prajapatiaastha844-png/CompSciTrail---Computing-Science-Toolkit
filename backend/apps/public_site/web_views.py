from django.db.models import Q
from django.shortcuts import render
from apps.curriculum.models import Bookmark, Category, LearningResource, ResourceProgress, Track
from .models import Announcement


def home_view(request):
    """Main Django Learning Portal with step-by-step levels, categories, search, and AI tags."""
    category_slug = request.GET.get("category", "").strip()
    difficulty_filter = request.GET.get("level", "").strip()
    tag_filter = request.GET.get("tag", "").strip()
    search_query = request.GET.get("q", "").strip()

    resources = LearningResource.objects.select_related("category", "track").filter(is_published=True)
    if category_slug:
        resources = resources.filter(category__slug=category_slug)
    if difficulty_filter:
        resources = resources.filter(difficulty__iexact=difficulty_filter)
    if search_query:
        resources = resources.filter(
            Q(title__icontains=search_query)
            | Q(summary__icontains=search_query)
            | Q(content__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )
    if tag_filter:
        tag_lower = tag_filter.lower()
        matching_ids = [
            item.id for item in resources if any(t.lower() == tag_lower for t in (item.tags or []))
        ]
        resources = resources.filter(id__in=matching_ids)

    bookmarked_ids = set()
    completed_ids = set()
    category_progress = []

    if request.user.is_authenticated:
        bookmarked_ids = set(
            Bookmark.objects.filter(user=request.user).values_list("resource_id", flat=True)
        )
        completed_ids = set(
            ResourceProgress.objects.filter(user=request.user, completed=True).values_list(
                "resource_id", flat=True
            )
        )
        for cat in Category.objects.all():
            total = cat.resources.filter(is_published=True).count()
            done = cat.resources.filter(is_published=True, id__in=completed_ids).count()
            if total > 0:
                category_progress.append(
                    {"name": cat.name, "done": done, "total": total, "percent": int((done / total) * 100)}
                )

    context = {
        "announcements": Announcement.objects.filter(is_published=True)[:3],
        "categories": Category.objects.all(),
        "resources": resources,
        "tracks": Track.objects.prefetch_related("topics").all(),
        "selected_category": category_slug,
        "selected_level": difficulty_filter,
        "selected_tag": tag_filter,
        "search_query": search_query,
        "bookmarked_ids": bookmarked_ids,
        "completed_ids": completed_ids,
        "category_progress": category_progress,
    }
    return render(request, "public_site/home.html", context)
