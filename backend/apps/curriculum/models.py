from urllib.parse import parse_qs, urlparse
from django.conf import settings
from django.db import models
from apps.core.contracts import TimestampedModel


class Track(TimestampedModel):
    """A Computing Science learning track (e.g., Algorithms, Systems)."""

    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return self.title


class Topic(TimestampedModel):
    """A curriculum topic belonging to a learning track."""

    track = models.ForeignKey(Track, related_name="topics", on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    difficulty = models.CharField(max_length=40, default="Beginner")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return f"{self.track.title}: {self.title}"


class Category(TimestampedModel):
    """Learning category for organizing educational resources and tutorials."""

    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class LearningResource(TimestampedModel):
    """Multi-format tutorial, PDF note, or video lecture with AI-based tags."""

    RESOURCE_TYPES = (
        ("tutorial", "Text Tutorial"),
        ("pdf", "PDF Notes"),
        ("video", "Video Lecture"),
        ("guide", "Step-by-Step Guide"),
    )

    DIFFICULTY_LEVELS = (
        ("Beginner", "Beginner"),
        ("Intermediate", "Intermediate"),
        ("Advanced", "Advanced"),
    )

    category = models.ForeignKey(
        Category, related_name="resources", on_delete=models.CASCADE
    )
    track = models.ForeignKey(
        Track, related_name="resources", on_delete=models.SET_NULL, null=True, blank=True
    )
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    resource_type = models.CharField(
        max_length=20, choices=RESOURCE_TYPES, default="tutorial"
    )
    difficulty = models.CharField(
        max_length=20, choices=DIFFICULTY_LEVELS, default="Beginner"
    )
    summary = models.TextField(blank=True)
    content = models.TextField()
    pdf_file = models.FileField(upload_to="resources/pdfs/", blank=True, null=True)
    video_url = models.URLField(blank=True)
    external_url = models.URLField(blank=True)
    tags = models.JSONField(default=list, blank=True)
    view_count = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="learning_resources",
    )

    class Meta:
        ordering = ["-created_at", "title"]

    def __str__(self):
        return self.title

    def get_embed_video_url(self):
        """Convert standard YouTube URLs into embeddable iframe URLs."""
        if not self.video_url:
            return ""
        parsed = urlparse(self.video_url)
        host = parsed.netloc.lower()
        if "youtube.com" in host:
            if parsed.path.startswith("/embed/"):
                return self.video_url
            video_id = parse_qs(parsed.query).get("v", [None])[0]
            if video_id:
                return f"https://www.youtube.com/embed/{video_id}"
        if "youtu.be" in host:
            video_id = parsed.path.lstrip("/")
            if video_id:
                return f"https://www.youtube.com/embed/{video_id}"
        return self.video_url


class Bookmark(TimestampedModel):
    """Saved learning resource for later student revision."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="bookmarks", on_delete=models.CASCADE
    )
    resource = models.ForeignKey(
        LearningResource, related_name="bookmarks", on_delete=models.CASCADE
    )

    class Meta:
        unique_together = ("user", "resource")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} -> {self.resource.title}"


class ResourceProgress(TimestampedModel):
    """Tracks tutorial completion per student for progress tracking."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="resource_progress", on_delete=models.CASCADE
    )
    resource = models.ForeignKey(
        LearningResource, related_name="progress_entries", on_delete=models.CASCADE
    )
    completed = models.BooleanField(default=True)

    class Meta:
        unique_together = ("user", "resource")
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.user.username}: {self.resource.title} ({'Done' if self.completed else 'In Progress'})"
