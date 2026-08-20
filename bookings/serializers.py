from rest_framework import serializers

from bookings.models import Booking
from payments.serializers import PaymentSerializer
from places.models import Place
from places.serializers import PlaceListSerializer


class BookingSerializer(serializers.ModelSerializer):
    place = PlaceListSerializer(read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id", "place", "booking_date", "booking_time", "guests",
            "notes", "status", "payments", "created_at",
        ]
        read_only_fields = ["id", "status", "payments", "created_at"]


class BookingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ["place", "booking_date", "booking_time", "guests", "notes"]

    def validate_place(self, place):
        if place.status != Place.Status.APPROVED:
            raise serializers.ValidationError("Ce lieu n'est pas disponible à la réservation.")
        return place

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return Booking.objects.create(**validated_data)


class BookingPaySerializer(serializers.Serializer):
    method = serializers.ChoiceField(choices=["airtel_money", "mtn_money", "card", "cash"])
