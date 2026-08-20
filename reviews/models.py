from django.db import models

from accounts.models import User
from places.models import Place


class Review(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, db_column="user_id", related_name="reviews")
    place = models.ForeignKey(Place, on_delete=models.CASCADE, db_column="place_id", related_name="reviews")
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "reviews"
        unique_together = (("user", "place"),)
        ordering = ["-created_at"]
