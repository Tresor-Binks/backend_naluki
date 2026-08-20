from django.urls import path

from places.views import CategoryListView, PlaceDetailView, PlaceListView

urlpatterns = [
    path("categories/", CategoryListView.as_view(), name="category-list"),
    path("places/", PlaceListView.as_view(), name="place-list"),
    path("places/<int:pk>/", PlaceDetailView.as_view(), name="place-detail"),
]
