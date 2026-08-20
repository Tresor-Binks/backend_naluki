import datetime

from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsProfessional
from config.exceptions import error_response
from bookings.models import Booking
from bookings.serializers import BookingSerializer
from core.media import InvalidImageError, delete_stored_image, store_uploaded_image
from places.models import Place, PlacePhoto, PlaceStatsDaily
from places.serializers import PlacePhotoSerializer, ProListingSerializer
from promotions.models import Promotion
from promotions.serializers import PromotionSerializer
from reviews.models import Review
from reviews.serializers import ReviewSerializer


def _get_owned_place_or_404(user):
    """
    Un professionnel est associé à son établissement via places.owner_id.
    On suppose un lieu par compte professionnel (cf. spécification).
    """
    return get_object_or_404(Place, owner=user)


class ProDashboardView(APIView):
    """GET /api/v1/pro/dashboard/ — stats des 7 derniers jours"""

    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def get(self, request):
        place = _get_owned_place_or_404(request.user)
        since = datetime.date.today() - datetime.timedelta(days=6)
        stats = PlaceStatsDaily.objects.filter(place=place, stat_date__gte=since).order_by("stat_date")

        daily = [
            {"date": s.stat_date, "views": s.views, "searches": s.searches, "calls": s.calls}
            for s in stats
        ]
        summary = {
            "views": sum(s.views for s in stats),
            "searches": sum(s.searches for s in stats),
            "calls": sum(s.calls for s in stats),
        }
        return Response({"place_id": place.id, "summary": summary, "daily": daily})


class ProListingView(generics.RetrieveUpdateAPIView):
    """GET/PATCH /api/v1/pro/listing/ — fiche de son établissement"""

    serializer_class = ProListingSerializer
    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def get_object(self):
        return _get_owned_place_or_404(self.request.user)


class ProBookingsListView(generics.ListAPIView):
    """GET /api/v1/pro/bookings/ — réservations reçues sur son établissement"""

    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def get_queryset(self):
        place = _get_owned_place_or_404(self.request.user)
        queryset = Booking.objects.filter(place=place).select_related("place", "place__category").prefetch_related("payments")
        status_param = self.request.query_params.get("status")
        if status_param:
            queryset = queryset.filter(status=status_param)
        return queryset


class ProPromotionsListCreateView(generics.ListCreateAPIView):
    """GET/POST /api/v1/pro/promotions/"""

    serializer_class = PromotionSerializer
    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def get_queryset(self):
        place = _get_owned_place_or_404(self.request.user)
        return Promotion.objects.filter(place=place)

    def create(self, request, *args, **kwargs):
        place = _get_owned_place_or_404(request.user)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        promotion = serializer.save(place=place)
        return Response(self.get_serializer(promotion).data, status=status.HTTP_201_CREATED)


class ProCoverUploadView(APIView):
    """
    POST /api/v1/pro/listing/cover/  (multipart/form-data, champ "cover")
    Remplace l'image de couverture de son établissement.
    """

    permission_classes = [permissions.IsAuthenticated, IsProfessional]
    parser_classes = [MultiPartParser]

    def post(self, request):
        place = _get_owned_place_or_404(request.user)
        uploaded_file = request.FILES.get("cover")
        if uploaded_file is None:
            return error_response("validation_error", "Champ 'cover' manquant.", status.HTTP_400_BAD_REQUEST)

        try:
            relative_path = store_uploaded_image(uploaded_file, subdir=f"places/{place.id}/cover")
        except InvalidImageError as exc:
            return error_response("validation_error", str(exc), status.HTTP_400_BAD_REQUEST)

        old_path = place.cover_image_url
        place.cover_image_url = relative_path
        place.save(update_fields=["cover_image_url", "updated_at"])
        delete_stored_image(old_path)

        return Response(ProListingSerializer(place).data, status=status.HTTP_201_CREATED)


class ProPhotoListCreateView(APIView):
    """
    POST /api/v1/pro/listing/photos/  (multipart/form-data, champ "photo",
    "position" optionnel) — ajoute une photo à la galerie.
    """

    permission_classes = [permissions.IsAuthenticated, IsProfessional]
    parser_classes = [MultiPartParser]

    def post(self, request):
        place = _get_owned_place_or_404(request.user)
        uploaded_file = request.FILES.get("photo")
        if uploaded_file is None:
            return error_response("validation_error", "Champ 'photo' manquant.", status.HTTP_400_BAD_REQUEST)

        try:
            relative_path = store_uploaded_image(uploaded_file, subdir=f"places/{place.id}/gallery")
        except InvalidImageError as exc:
            return error_response("validation_error", str(exc), status.HTTP_400_BAD_REQUEST)

        position = request.data.get("position", 0)
        photo = PlacePhoto.objects.create(place=place, image_url=relative_path, position=position)
        return Response(PlacePhotoSerializer(photo).data, status=status.HTTP_201_CREATED)


class ProPhotoDeleteView(APIView):
    """DELETE /api/v1/pro/listing/photos/{photo_id}/"""

    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def delete(self, request, photo_id):
        place = _get_owned_place_or_404(request.user)
        photo = get_object_or_404(PlacePhoto, pk=photo_id, place=place)
        delete_stored_image(photo.image_url)
        photo.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProReviewsListView(generics.ListAPIView):
    """GET /api/v1/pro/reviews/ — avis reçus + répartition des notes"""

    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated, IsProfessional]

    def get_queryset(self):
        place = _get_owned_place_or_404(self.request.user)
        return Review.objects.filter(place=place).select_related("user")

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        breakdown = {str(i): 0 for i in range(1, 6)}
        for rating in queryset.values_list("rating", flat=True):
            breakdown[str(rating)] = breakdown.get(str(rating), 0) + 1

        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page if page is not None else queryset, many=True)
        if page is not None:
            paginated = self.get_paginated_response(serializer.data)
            paginated.data["rating_breakdown"] = breakdown
            return paginated
        return Response({"results": serializer.data, "rating_breakdown": breakdown})
