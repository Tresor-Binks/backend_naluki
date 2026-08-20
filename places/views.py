from rest_framework import generics, permissions

from places.filters import filter_places_queryset
from places.models import Category, Place
from places.serializers import CategorySerializer, PlaceDetailSerializer, PlaceListSerializer


class CategoryListView(generics.ListAPIView):
    """GET /api/v1/categories/"""

    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None


class PlaceListView(generics.ListAPIView):
    """
    GET /api/v1/places/
    Query params : category, city, area, min_rating, price_level, search
    Seuls les lieux approuvés apparaissent dans les résultats publics.
    """

    serializer_class = PlaceListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = Place.objects.select_related("category").filter(status=Place.Status.APPROVED)
        return filter_places_queryset(queryset, self.request.query_params).order_by("-rating")


class PlaceDetailView(generics.RetrieveAPIView):
    """
    GET /api/v1/places/{id}/
    Un lieu non approuvé (pending/rejected) n'est visible que par son
    propriétaire ou un admin — cohérent avec la règle de modération.
    """

    serializer_class = PlaceDetailSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Place.objects.select_related("category", "owner").prefetch_related("photos")

    def get_object(self):
        obj = super().get_object()
        user = self.request.user
        if obj.status != Place.Status.APPROVED:
            is_owner = user.is_authenticated and obj.owner_id == user.id
            is_admin = user.is_authenticated and user.role == "admin"
            if not (is_owner or is_admin):
                from django.http import Http404
                raise Http404
        return obj
