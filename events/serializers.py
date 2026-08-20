from rest_framework import serializers

from core.media import absolute_media_url
from events.models import Event


class EventSerializer(serializers.ModelSerializer):
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id", "organizer", "place", "title", "venue", "description",
            "cover_image_url", "start_at", "end_at",
        ]

    def get_cover_image_url(self, obj):
        return absolute_media_url(obj.cover_image_url)
