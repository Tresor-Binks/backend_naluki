from rest_framework import serializers

from core.media import absolute_media_url
from places.models import Amenity, Category, Place, PlacePhoto


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "icon"]


class AmenitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Amenity
        fields = ["id", "name", "icon"]


class PlacePhotoSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = PlacePhoto
        fields = ["id", "image_url", "position"]

    def get_image_url(self, obj):
        return absolute_media_url(obj.image_url)


class PlaceListSerializer(serializers.ModelSerializer):
    """Vue allégée pour les listes (Accueil, Explorer, Carte, Filtres)."""

    category = CategorySerializer(read_only=True)
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Place
        fields = [
            "id", "name", "type", "category", "city", "area",
            "price_level", "rating", "review_count", "is_open",
            "cover_image_url", "latitude", "longitude",
        ]

    def get_cover_image_url(self, obj):
        return absolute_media_url(obj.cover_image_url)


class PlaceDetailSerializer(serializers.ModelSerializer):
    """Vue complète pour l'écran de détail : photos, équipements, avis récents."""

    category = CategorySerializer(read_only=True)
    photos = PlacePhotoSerializer(many=True, read_only=True)
    amenities = serializers.SerializerMethodField()
    recent_reviews = serializers.SerializerMethodField()
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Place
        fields = [
            "id", "owner", "name", "type", "category", "description",
            "city", "area", "address", "latitude", "longitude",
            "price_level", "rating", "review_count", "is_open",
            "cover_image_url", "status", "photos", "amenities",
            "recent_reviews", "created_at",
        ]
        read_only_fields = ["owner", "status", "rating", "review_count"]

    def get_cover_image_url(self, obj):
        return absolute_media_url(obj.cover_image_url)

    def get_amenities(self, obj):
        return AmenitySerializer(
            Amenity.objects.filter(place_amenities__place=obj), many=True
        ).data

    def get_recent_reviews(self, obj):
        # Import local pour éviter une dépendance circulaire places <-> reviews.
        from reviews.serializers import ReviewSerializer

        reviews = obj.reviews.select_related("user").order_by("-created_at")[:5]
        return ReviewSerializer(reviews, many=True).data


class ProListingSerializer(serializers.ModelSerializer):
    """
    Utilisée par l'espace pro pour voir/modifier sa fiche établissement.

    `cover_image_url` et `photos` sont en lecture seule ici : ils ne se
    modifient que via les endpoints d'upload dédiés (POST
    /pro/listing/cover/ et /pro/listing/photos/), jamais en passant une URL
    arbitraire dans le PATCH — cf. règle "on ne stocke que des chemins
    gérés par le serveur, pas des URLs fournies par le client".
    """

    photos = PlacePhotoSerializer(many=True, read_only=True)
    amenities = serializers.SerializerMethodField()
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Place
        fields = [
            "id", "category", "name", "type", "description", "city", "area",
            "address", "latitude", "longitude", "price_level", "is_open",
            "cover_image_url", "status", "rating", "review_count",
            "photos", "amenities",
        ]
        read_only_fields = ["id", "status", "rating", "review_count"]

    def get_cover_image_url(self, obj):
        return absolute_media_url(obj.cover_image_url)

    def get_amenities(self, obj):
        return AmenitySerializer(
            Amenity.objects.filter(place_amenities__place=obj), many=True
        ).data
