from django.conf import settings
from django.db import models
from apps.core.contracts import TimestampedModel


class AdminAuditLog(TimestampedModel):
    """Audit trail entry for actions performed in the Web Admin panel."""

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="admin_audit_logs",
    )
    action = models.CharField(max_length=120)
    target = models.CharField(max_length=150, blank=True)
    details = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} ({self.target})"
