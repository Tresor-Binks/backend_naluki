from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from bookings.models import Booking
from config.exceptions import error_response
from bookings.serializers import BookingCreateSerializer, BookingPaySerializer, BookingSerializer
from payments.models import Payment
from payments.serializers import PaymentSerializer


class BookingListCreateView(generics.ListCreateAPIView):
    """
    GET /api/v1/bookings/  — mes réservations, filtrable par ?status=
    POST /api/v1/bookings/ — créer une réservation
    """

    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        return BookingCreateSerializer if self.request.method == "POST" else BookingSerializer

    def get_queryset(self):
        queryset = Booking.objects.filter(user=self.request.user).select_related("place", "place__category").prefetch_related("payments")
        status_param = self.request.query_params.get("status")
        if status_param:
            queryset = queryset.filter(status=status_param)
        return queryset

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking = serializer.save()
        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


class BookingPayView(APIView):
    """
    POST /api/v1/bookings/{id}/pay/  {"method": "airtel_money"}

    Mock : aucune vraie passerelle Mobile Money/carte pour l'instant. On
    crée un paiement, on le marque immédiatement "paid", et on passe la
    réservation en "confirmed".
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            booking = Booking.objects.get(pk=pk, user=request.user)
        except Booking.DoesNotExist:
            return error_response("not_found", "Réservation introuvable.", 404)

        serializer = BookingPaySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        payment = Payment.objects.create(
            booking=booking,
            method=serializer.validated_data["method"],
            amount=0,
            currency="XAF",
            status=Payment.Status.PAID,
            transaction_reference=f"MOCK-{booking.id}-{int(timezone.now().timestamp())}",
            paid_at=timezone.now(),
        )
        booking.status = Booking.Status.CONFIRMED
        booking.save(update_fields=["status", "updated_at"])

        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)
