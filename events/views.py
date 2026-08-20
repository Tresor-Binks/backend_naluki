import datetime

from django.utils import timezone
from rest_framework import generics, permissions

from events.models import Event
from events.serializers import EventSerializer


class EventListView(generics.ListAPIView):
    """
    GET /api/v1/events/
    Query param ?period= upcoming | today | weekend (défaut : upcoming)
    """

    serializer_class = EventSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = Event.objects.select_related("organizer", "place")
        period = self.request.query_params.get("period", "upcoming")
        now = timezone.now()

        if period == "today":
            queryset = queryset.filter(start_at__date=now.date())
        elif period == "weekend":
            days_until_saturday = (5 - now.weekday()) % 7
            saturday = (now + datetime.timedelta(days=days_until_saturday)).date()
            sunday = saturday + datetime.timedelta(days=1)
            queryset = queryset.filter(start_at__date__in=[saturday, sunday])
        else:  # upcoming
            queryset = queryset.filter(start_at__gte=now)

        return queryset.order_by("start_at")
