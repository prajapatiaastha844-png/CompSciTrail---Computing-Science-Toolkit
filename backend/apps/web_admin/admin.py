from django.contrib import admin
from .models import AdminAuditLog


@admin.register(AdminAuditLog)
class AdminAuditLogAdmin(admin.ModelAdmin):
    list_display = ("action", "target", "actor", "created_at")
    list_filter = ("action",)
    search_fields = ("action", "target", "details")
