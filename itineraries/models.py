from django.db import models

from places.models import Place


class Itinerary(models.Model):
    id = models.BigAutoField(primary_key=True)
    title = models.CharField(max_length=150)
    subtitle = models.CharField(max_length=200, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    cover_image_url = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "itineraries"


class ItineraryPlace(models.Model):
    id = models.BigAutoField(primary_key=True)
    itinerary = models.ForeignKey(Itinerary, on_delete=models.CASCADE, db_column="itinerary_id", related_name="itinerary_places")
    place = models.ForeignKey(Place, on_delete=models.CASCADE, db_column="place_id", related_name="itinerary_places")
    position = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = "itinerary_places"
        ordering = ["position"]
        unique_together = (("itinerary", "place"),)
