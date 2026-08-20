from rest_framework import serializers

from payments.models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            "id", "booking", "method", "amount", "currency",
            "status", "transaction_reference", "paid_at", "created_at",
        ]
        read_only_fields = fields
