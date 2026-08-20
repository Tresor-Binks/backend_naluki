from rest_framework import generics, permissions

from itineraries.models import Itinerary
from itineraries.serializers import ItinerarySerializer


class ItineraryListView(generics.ListAPIView):
    """GET /api/v1/itineraries/ — avec les lieux inclus, triés par position"""

    queryset = Itinerary.objects.all().prefetch_related("itinerary_places__place__category")
    serializer_class = ItinerarySerializer
    permission_classes = [permissions.AllowAny]
