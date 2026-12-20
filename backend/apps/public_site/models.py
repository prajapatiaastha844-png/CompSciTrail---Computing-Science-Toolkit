from django.db import models
from apps.core.contracts import TimestampedModel


class Announcement(TimestampedModel):
    """Public announcement displayed on the CompSciTrail User Panel."""

    title = models.CharField(max_length=200)
    summary = models.TextField(blank=True)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
