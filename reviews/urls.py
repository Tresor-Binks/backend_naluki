from django.urls import path

from reviews.views import PlaceReviewListCreateView

urlpatterns = [
    path("places/<int:place_id>/reviews/", PlaceReviewListCreateView.as_view(), name="place-review-list-create"),
]
