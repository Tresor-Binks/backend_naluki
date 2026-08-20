from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.response import Response

from places.models import Place
from reviews.models import Review
from reviews.serializers import ReviewCreateSerializer, ReviewSerializer


class PlaceReviewListCreateView(generics.ListCreateAPIView):
    """
    GET /api/v1/places/{id}/reviews/  — avis d'un lieu + répartition des notes
    POST /api/v1/places/{id}/reviews/ — poser un avis (auth requis, 1/utilisateur/lieu)
    """

    def get_serializer_class(self):
        return ReviewCreateSerializer if self.request.method == "POST" else ReviewSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def get_place(self):
        return get_object_or_404(Place, pk=self.kwargs["place_id"])

    def get_queryset(self):
        return Review.objects.filter(place_id=self.kwargs["place_id"]).select_related("user")

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        breakdown = {str(i): 0 for i in range(1, 6)}
        for rating in queryset.values_list("rating", flat=True):
            breakdown[str(rating)] = breakdown.get(str(rating), 0) + 1

        page = self.paginate_queryset(queryset)
        serializer = ReviewSerializer(page if page is not None else queryset, many=True)

        if page is not None:
            paginated = self.get_paginated_response(serializer.data)
            paginated.data["rating_breakdown"] = breakdown
            return paginated

        return Response({"results": serializer.data, "rating_breakdown": breakdown})

    def create(self, request, *args, **kwargs):
        place = self.get_place()
        serializer = self.get_serializer(data=request.data, context={"request": request, "place": place})
        serializer.is_valid(raise_exception=True)
        review = serializer.save()
        return Response(ReviewSerializer(review).data, status=status.HTTP_201_CREATED)
