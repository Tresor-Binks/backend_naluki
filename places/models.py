from django.db import models

from accounts.models import User


class Category(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=80, unique=True)
    icon = models.CharField(max_length=80, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "categories"
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Place(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        APPROVED = "approved", "Approuvé"
        REJECTED = "rejected", "Rejeté"

    id = models.BigAutoField(primary_key=True)
    owner = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        db_column="owner_id", related_name="places",
    )
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, db_column="category_id", related_name="places",
    )
    name = models.CharField(max_length=150)
    type = models.CharField(max_length=100, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    city = models.CharField(max_length=100, default="Brazzaville")
    area = models.CharField(max_length=100, null=True, blank=True)
    address = models.CharField(max_length=255, null=True, blank=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    price_level = models.PositiveSmallIntegerField(null=True, blank=True)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=0)
    review_count = models.PositiveIntegerField(default=0)
    is_open = models.BooleanField(default=True)
    cover_image_url = models.CharField(max_length=255, null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    reviewed_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        db_column="reviewed_by", related_name="moderated_places",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "places"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class PlacePhoto(models.Model):
    id = models.BigAutoField(primary_key=True)
    place = models.ForeignKey(Place, on_delete=models.CASCADE, db_column="place_id", related_name="photos")
    image_url = models.CharField(max_length=255)
    position = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "place_photos"
        ordering = ["position"]


class Amenity(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=80, unique=True)
    icon = models.CharField(max_length=80, null=True, blank=True)

    class Meta:
        db_table = "amenities"
        verbose_name_plural = "amenities"

    def __str__(self):
        return self.name


class PlaceAmenity(models.Model):
    """
    Table pivot place_amenities : clé primaire composite (place_id,
    amenity_id) en base, sans colonne id de substitution. On mappe ça avec
    models.CompositePrimaryKey (Django 5.2+) plutôt que de laisser Django
    ajouter un id implicite qui n'existerait pas en base.
    """

    place = models.ForeignKey(Place, on_delete=models.CASCADE, db_column="place_id", related_name="place_amenities")
    amenity = models.ForeignKey(Amenity, on_delete=models.CASCADE, db_column="amenity_id", related_name="place_amenities")
    pk = models.CompositePrimaryKey("place_id", "amenity_id")

    class Meta:
        db_table = "place_amenities"


class PlaceStatsDaily(models.Model):
    id = models.BigAutoField(primary_key=True)
    place = models.ForeignKey(Place, on_delete=models.CASCADE, db_column="place_id", related_name="daily_stats")
    stat_date = models.DateField()
    views = models.PositiveIntegerField(default=0)
    searches = models.PositiveIntegerField(default=0)
    calls = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "place_stats_daily"
        unique_together = (("place", "stat_date"),)
        ordering = ["stat_date"]
