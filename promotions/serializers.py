from rest_framework import serializers

from promotions.models import Promotion


class PromotionSerializer(serializers.ModelSerializer):
    is_currently_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = Promotion
        fields = [
            "id", "place", "title", "description", "discount_percent",
            "start_date", "end_date", "status", "is_currently_active", "created_at",
        ]
        read_only_fields = ["id", "place", "created_at", "is_currently_active"]
