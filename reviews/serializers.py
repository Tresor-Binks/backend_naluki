from rest_framework import serializers

from reviews.models import Review


class ReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.full_name", read_only=True)
    user_avatar_url = serializers.CharField(source="user.avatar_url", read_only=True)

    class Meta:
        model = Review
        fields = ["id", "user", "user_name", "user_avatar_url", "rating", "comment", "created_at"]
        read_only_fields = ["id", "user", "user_name", "user_avatar_url", "created_at"]


class ReviewCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ["rating", "comment"]

    def validate_rating(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError("La note doit être comprise entre 1 et 5.")
        return value

    def create(self, validated_data):
        user = self.context["request"].user
        place = self.context["place"]
        if Review.objects.filter(user=user, place=place).exists():
            raise serializers.ValidationError("Vous avez déjà laissé un avis pour ce lieu.")
        return Review.objects.create(user=user, place=place, **validated_data)
