from django.urls import path

from favorites.views import FavoriteDeleteView, FavoriteListCreateView

urlpatterns = [
    path("", FavoriteListCreateView.as_view(), name="favorite-list-create"),
    path("<int:place_id>/", FavoriteDeleteView.as_view(), name="favorite-delete"),
]
