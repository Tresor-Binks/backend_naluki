from django.db import models

from accounts.models import User
from places.models import Place


class Event(models.Model):
    id = models.BigAutoField(primary_key=True)
    organizer = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        db_column="organizer_id", related_name="organized_events",
    )
    place = models.ForeignKey(
        Place, null=True, blank=True, on_delete=models.SET_NULL,
        db_column="place_id", related_name="events",
    )
    title = models.CharField(max_length=150)
    venue = models.CharField(max_length=150, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    cover_image_url = models.CharField(max_length=255, null=True, blank=True)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "events"
        ordering = ["start_at"]
