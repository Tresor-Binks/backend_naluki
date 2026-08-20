from django.db.models import Avg, Count
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from reviews.models import Review


def _recalculate_place_rating(place):
    aggregate = place.reviews.aggregate(avg_rating=Avg("rating"), count=Count("id"))
    place.rating = round(aggregate["avg_rating"] or 0, 1)
    place.review_count = aggregate["count"] or 0
    place.save(update_fields=["rating", "review_count"])


@receiver(post_save, sender=Review)
def on_review_saved(sender, instance, **kwargs):
    _recalculate_place_rating(instance.place)


@receiver(post_delete, sender=Review)
def on_review_deleted(sender, instance, **kwargs):
    _recalculate_place_rating(instance.place)
