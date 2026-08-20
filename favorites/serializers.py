from rest_framework import serializers

from favorites.models import Favorite
from places.models import Place
from places.serializers import PlaceListSerializer


class FavoriteSerializer(serializers.ModelSerializer):
    place = PlaceListSerializer(read_only=True)
    place_id = serializers.PrimaryKeyRelatedField(
        queryset=Place.objects.all(), source="place", write_only=True
    )

    class Meta:
        model = Favorite
        fields = ["id", "place", "place_id", "created_at"]

    def validate(self, attrs):
        user = self.context["request"].user
        place = attrs["place"]
        if Favorite.objects.filter(user=user, place=place).exists():
            raise serializers.ValidationError("Ce lieu est déjà dans vos favoris.")
        return attrs

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return Favorite.objects.create(**validated_data)
