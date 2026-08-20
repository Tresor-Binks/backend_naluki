from django.urls import path

from bookings.views import BookingListCreateView, BookingPayView

urlpatterns = [
    path("", BookingListCreateView.as_view(), name="booking-list-create"),
    path("<int:pk>/pay/", BookingPayView.as_view(), name="booking-pay"),
]
