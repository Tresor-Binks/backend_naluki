from django.urls import path

from itineraries.views import ItineraryListView

urlpatterns = [
    path("", ItineraryListView.as_view(), name="itinerary-list"),
]
