from django.contrib import admin

from places.models import Amenity, Category, Place, PlaceAmenity, PlacePhoto, PlaceStatsDaily


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug")


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "category", "city", "status", "rating", "review_count", "owner")
    list_filter = ("status", "category", "city")
    search_fields = ("name", "city", "area")


admin.site.register(Amenity)
admin.site.register(PlacePhoto)
admin.site.register(PlaceStatsDaily)
