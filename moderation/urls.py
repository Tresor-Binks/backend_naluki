from django.urls import path

from moderation.views import (
    AdminStatsView,
    ModerationApproveView,
    ModerationListView,
    ModerationRejectView,
)

urlpatterns = [
    path("moderation/", ModerationListView.as_view(), name="admin-moderation-list"),
    path("moderation/<int:place_id>/approve/", ModerationApproveView.as_view(), name="admin-moderation-approve"),
    path("moderation/<int:place_id>/reject/", ModerationRejectView.as_view(), name="admin-moderation-reject"),
    path("stats/", AdminStatsView.as_view(), name="admin-stats"),
]
