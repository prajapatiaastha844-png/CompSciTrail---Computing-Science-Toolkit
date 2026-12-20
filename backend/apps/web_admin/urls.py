from django.urls import path
from .views import AdminAuditLogListView, AdminDashboardSummaryView

urlpatterns = [
    path("dashboard/", AdminDashboardSummaryView.as_view(), name="web-admin-dashboard"),
    path("audit-logs/", AdminAuditLogListView.as_view(), name="web-admin-audit-logs"),
]
