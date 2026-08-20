from django.db.models import Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import IsAdminRole
from bookings.models import Booking
from payments.models import Payment
from places.models import Place
from places.serializers import PlaceDetailSerializer


class ModerationListView(generics.ListAPIView):
    """GET /api/v1/admin/moderation/ — lieux en attente"""

    serializer_class = PlaceDetailSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get_queryset(self):
        return Place.objects.filter(status=Place.Status.PENDING).select_related("category", "owner")


class ModerationApproveView(APIView):
    """POST /api/v1/admin/moderation/{place_id}/approve/"""

    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def post(self, request, place_id):
        place = get_object_or_404(Place, pk=place_id)
        place.status = Place.Status.APPROVED
        place.reviewed_by = request.user
        place.reviewed_at = timezone.now()
        place.save(update_fields=["status", "reviewed_by", "reviewed_at", "updated_at"])
        return Response(PlaceDetailSerializer(place).data, status=status.HTTP_200_OK)


class ModerationRejectView(APIView):
    """POST /api/v1/admin/moderation/{place_id}/reject/"""

    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def post(self, request, place_id):
        place = get_object_or_404(Place, pk=place_id)
        place.status = Place.Status.REJECTED
        place.reviewed_by = request.user
        place.reviewed_at = timezone.now()
        place.save(update_fields=["status", "reviewed_by", "reviewed_at", "updated_at"])
        return Response(PlaceDetailSerializer(place).data, status=status.HTTP_200_OK)


class AdminStatsView(APIView):
    """GET /api/v1/admin/stats/ — statistiques globales"""

    permission_classes = [permissions.IsAuthenticated, IsAdminRole]

    def get(self, request):
        revenue = Payment.objects.filter(status=Payment.Status.PAID).aggregate(total=Sum("amount"))["total"] or 0
        return Response({
            "users_count": User.objects.count(),
            "places_count": Place.objects.count(),
            "places_pending_count": Place.objects.filter(status=Place.Status.PENDING).count(),
            "bookings_count": Booking.objects.count(),
            "revenue_total": revenue,
        })
