from django.conf import settings
from django.db import models
from apps.core.contracts import TimestampedModel


class UserProfile(TimestampedModel):
    """Account profile extending Django User with role metadata for Web Admin."""

    ROLE_CHOICES = (
        ("admin", "Web Admin"),
        ("mentor", "Mentor"),
        ("learner", "Learner"),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="learner")

    class Meta:
        ordering = ["user__username"]

    def __str__(self):
        return f"{self.user.username} ({self.role})"
