from rest_framework import serializers
from .models import AdminAuditLog


class AdminAuditLogSerializer(serializers.ModelSerializer):
    actor_username = serializers.CharField(source="actor.username", read_only=True)

    class Meta:
        model = AdminAuditLog
        fields = ("id", "actor_username", "action", "target", "details", "created_at")
