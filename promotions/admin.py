from django.contrib import admin

from promotions.models import Promotion


@admin.register(Promotion)
class PromotionAdmin(admin.ModelAdmin):
    list_display = ("id", "place", "title", "discount_percent", "start_date", "end_date", "status")
    list_filter = ("status",)
