from django.db import models

from accounts.models import User
from places.models import Place


class Favorite(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, db_column="user_id", related_name="favorites")
    place = models.ForeignKey(Place, on_delete=models.CASCADE, db_column="place_id", related_name="favorited_by")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "favorites"
        unique_together = (("user", "place"),)
        ordering = ["-created_at"]
