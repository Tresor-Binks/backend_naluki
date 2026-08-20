from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from config.exceptions import error_response
from favorites.models import Favorite
from favorites.serializers import FavoriteSerializer


class FavoriteListCreateView(generics.ListCreateAPIView):
    """
    GET /api/v1/favorites/  — mes favoris
    POST /api/v1/favorites/ — ajouter {"placeId": ...}
    """

    serializer_class = FavoriteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user).select_related("place", "place__category")


class FavoriteDeleteView(APIView):
    """DELETE /api/v1/favorites/{place_id}/"""

    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, place_id):
        deleted, _ = Favorite.objects.filter(user=request.user, place_id=place_id).delete()
        if not deleted:
            return error_response("not_found", "Favori introuvable.", 404)
        return Response(status=204)
