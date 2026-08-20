from django.contrib import admin

from itineraries.models import Itinerary, ItineraryPlace


class ItineraryPlaceInline(admin.TabularInline):
    model = ItineraryPlace
    extra = 1


@admin.register(Itinerary)
class ItineraryAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "subtitle")
    inlines = [ItineraryPlaceInline]
