from django.urls import path

from .views import (
    BookingAssistantView,
    EventBookingCreateView,
    EventEstimateView,
    EventInquiryCreateView,
    FeaturedEventsView,
    BookingPaymentOptionsView,
    RazorpayOrderView,
    RazorpayVerifyView,
    WebsiteTextView,
)

urlpatterns = [
    path("events/", FeaturedEventsView.as_view(), name="featured-events"),
    path("inquiries/", EventInquiryCreateView.as_view(), name="inquiry-create"),
    path("bookings/", EventBookingCreateView.as_view(), name="booking-create"),
    path("estimates/", EventEstimateView.as_view(), name="event-estimate"),
    path("assistant/", BookingAssistantView.as_view(), name="booking-assistant"),
    path("payment-options/", BookingPaymentOptionsView.as_view(), name="booking-payment-options"),
    path("razorpay/create-order/", RazorpayOrderView.as_view(), name="razorpay-create-order"),
    path("razorpay/verify-payment/", RazorpayVerifyView.as_view(), name="razorpay-verify-payment"),
    path("website-text/", WebsiteTextView.as_view(), name="website-text"),
]
