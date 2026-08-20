from django.urls import path

from pro.views import (
    ProBookingsListView,
    ProCoverUploadView,
    ProDashboardView,
    ProListingView,
    ProPhotoDeleteView,
    ProPhotoListCreateView,
    ProPromotionsListCreateView,
    ProReviewsListView,
)

urlpatterns = [
    path("dashboard/", ProDashboardView.as_view(), name="pro-dashboard"),
    path("listing/", ProListingView.as_view(), name="pro-listing"),
    path("listing/cover/", ProCoverUploadView.as_view(), name="pro-listing-cover"),
    path("listing/photos/", ProPhotoListCreateView.as_view(), name="pro-listing-photos"),
    path("listing/photos/<int:photo_id>/", ProPhotoDeleteView.as_view(), name="pro-listing-photo-delete"),
    path("bookings/", ProBookingsListView.as_view(), name="pro-bookings"),
    path("promotions/", ProPromotionsListCreateView.as_view(), name="pro-promotions"),
    path("reviews/", ProReviewsListView.as_view(), name="pro-reviews"),
]
