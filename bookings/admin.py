from django.contrib import admin

from bookings.models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "place", "booking_date", "booking_time", "guests", "status")
    list_filter = ("status", "booking_date")
