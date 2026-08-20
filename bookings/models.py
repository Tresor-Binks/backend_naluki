from django.db import models

from accounts.models import User
from places.models import Place


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        CONFIRMED = "confirmed", "Confirmée"
        CANCELLED = "cancelled", "Annulée"

    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, db_column="user_id", related_name="bookings")
    place = models.ForeignKey(Place, on_delete=models.CASCADE, db_column="place_id", related_name="bookings")
    booking_date = models.DateField()
    booking_time = models.TimeField()
    guests = models.PositiveSmallIntegerField(default=1)
    notes = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "bookings"
        ordering = ["-booking_date", "-booking_time"]
