from rest_framework import serializers

from core.media import absolute_media_url
from itineraries.models import Itinerary, ItineraryPlace
from places.serializers import PlaceListSerializer


class ItineraryPlaceSerializer(serializers.ModelSerializer):
    place = PlaceListSerializer(read_only=True)

    class Meta:
        model = ItineraryPlace
        fields = ["place", "position"]


class ItinerarySerializer(serializers.ModelSerializer):
    places = serializers.SerializerMethodField()
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Itinerary
        fields = ["id", "title", "subtitle", "description", "cover_image_url", "places"]

    def get_cover_image_url(self, obj):
        return absolute_media_url(obj.cover_image_url)

    def get_places(self, obj):
        items = obj.itinerary_places.select_related("place", "place__category").order_by("position")
        return ItineraryPlaceSerializer(items, many=True).data
