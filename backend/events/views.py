from decimal import Decimal

from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import EventBooking, EventInquiry, WebsiteText
from .notifications import send_inquiry_thank_you
from .serializers import EventBookingSerializer, EventInquirySerializer


EVENT_RATES = {
    "product launch": {"base": Decimal("3500"), "per_guest": Decimal("65"), "label": "Product launch"},
    "company off-site": {"base": Decimal("4200"), "per_guest": Decimal("85"), "label": "Company off-site"},
    "private celebration": {"base": Decimal("2400"), "per_guest": Decimal("55"), "label": "Private celebration"},
}
DEFAULT_RATE = {"base": Decimal("3000"), "per_guest": Decimal("70"), "label": "Custom event"}


def calculate_estimate(event_type, guest_count):
    rate = EVENT_RATES.get(event_type.strip().lower(), DEFAULT_RATE)
    venue_and_production = rate["base"]
    guest_experience = rate["per_guest"] * guest_count
    coordination = (venue_and_production + guest_experience) * Decimal("0.12")
    total = venue_and_production + guest_experience + coordination
    return {
        "event_type": rate["label"],
        "guest_count": guest_count,
        "line_items": [
            {"label": "Creative, venue & production allowance", "amount": venue_and_production},
            {"label": f"Guest experience ({guest_count} guests)", "amount": guest_experience},
            {"label": "Planning & coordination (12%)", "amount": coordination},
        ],
        "estimated_total": total,
    }


class FeaturedEventsView(APIView):
    """Demo content for the landing-page event-format carousel."""

    def get(self, request):
        text = {item.key: item.value for item in WebsiteText.objects.all()}
        return Response(
            [
                {
                    "title": text.get("event_1_title", "Product launches"),
                    "description": text.get("event_1_copy", "High-energy reveals built for press, partners, and social momentum."),
                    "tag": text.get("event_1_tag", "Brand experience"),
                },
                {
                    "title": text.get("event_2_title", "Company off-sites"),
                    "description": text.get("event_2_copy", "Focused, memorable gatherings that get teams out of the ordinary."),
                    "tag": text.get("event_2_tag", "Team culture"),
                },
                {
                    "title": text.get("event_3_title", "Private celebrations"),
                    "description": text.get("event_3_copy", "Intimate dinners and milestone moments with every detail considered."),
                    "tag": text.get("event_3_tag", "Social occasions"),
                },
            ]
        )


class EventInquiryCreateView(generics.CreateAPIView):
    queryset = EventInquiry.objects.all()
    serializer_class = EventInquirySerializer

    def perform_create(self, serializer):
        inquiry = serializer.save()
        send_inquiry_thank_you(inquiry)


class EventBookingCreateView(generics.CreateAPIView):
    queryset = EventBooking.objects.all()
    serializer_class = EventBookingSerializer

    def perform_create(self, serializer):
        event_type = serializer.validated_data["event_type"]
        guest_count = serializer.validated_data["guest_count"]
        estimate = calculate_estimate(event_type, guest_count)
        serializer.save(estimated_total=estimate["estimated_total"])


class WebsiteTextView(APIView):
    """Public read-only CMS values consumed by the React landing page."""

    def get(self, request):
        return Response({item.key: item.value for item in WebsiteText.objects.all()})


class BookingPaymentOptionsView(APIView):
    """Returns payment methods only after the team has confirmed a booking."""

    def post(self, request):
        reference = str(request.data.get("reference", "")).strip().upper()
        email = str(request.data.get("email", "")).strip().lower()
        try:
            booking = EventBooking.objects.get(reference=reference, email__iexact=email)
        except EventBooking.DoesNotExist:
            return Response({"detail": "We could not find that booking reference and email address."}, status=status.HTTP_404_NOT_FOUND)

        if booking.status != EventBooking.Status.CONFIRMED:
            return Response(
                {"detail": "Payment options unlock when the Luma team confirms your booking."},
                status=status.HTTP_409_CONFLICT,
            )

        return Response(
            {
                "reference": booking.reference,
                "event_type": booking.event_type,
                "event_date": booking.event_date,
                "estimated_total": booking.estimated_total,
                "payment_status": booking.payment_status,
                "preferred_method": booking.payment_preference,
                "payment_options": [
                    {"value": value, "label": label}
                    for value, label in EventBooking.PaymentPreference.choices
                ],
                "notice": "Choose your preferred method. A secure payment gateway is required to collect a real payment.",
            }
        )


class EventEstimateView(APIView):
    """Returns a transparent planning estimate for the chat's billing panel."""

    def post(self, request):
        event_type = str(request.data.get("event_type", "")).strip()
        try:
            guest_count = int(request.data.get("guest_count", 0))
        except (TypeError, ValueError):
            guest_count = 0

        if not event_type:
            raise ValidationError({"event_type": "Tell us what kind of event you are planning."})
        if guest_count < 1:
            raise ValidationError({"guest_count": "Guest count must be at least 1."})

        return Response(calculate_estimate(event_type, guest_count), status=status.HTTP_200_OK)


class BookingAssistantView(APIView):
    """Small, intentionally scoped booking assistant — not a general chatbot."""

    EVENT_TERMS = {
        "event", "events", "booking", "book", "bookings", "inquiry", "inquiries",
        "enquiry", "enquiries", "estimate", "estimates", "quote", "quotes", "price",
        "prices", "cost", "costs", "budget", "guest", "guests", "venue", "venues",
        "launch", "off-site", "offsite", "celebration", "celebrations", "party", "parties",
        "luma", "gathering", "gatherings", "website", "services", "service", "contact",
        "date", "dates", "availability", "available", "plan", "planning",
    }

    def post(self, request):
        message = str(request.data.get("message", "")).strip()
        if not message:
            raise ValidationError({"message": "Please write a booking or event question."})
        if len(message) > 500:
            raise ValidationError({"message": "Please keep your message under 500 characters."})

        words = {word.strip("?!.,:;()[]{}\"'") for word in message.lower().split()}
        if not words.intersection(self.EVENT_TERMS) and words.isdisjoint({"hello", "hi", "hey"}):
            reply = (
                "I am Luma's event booking assistant, so I can only help with this website, "
                "event planning, bookings, enquiries, and estimates."
            )
        elif words.intersection({"price", "prices", "cost", "costs", "budget", "quote", "quotes", "estimate", "estimates"}):
            reply = "I can prepare an illustrative itemized estimate based on your event type and guest count. Choose Get an estimate below."
        elif words.intersection({"book", "booking", "bookings", "availability", "available", "date", "dates"}):
            reply = "You can send a booking request here with your preferred date. Our team will confirm availability before anything is reserved."
        elif words.intersection({"inquiry", "inquiries", "enquiry", "enquiries", "contact"}):
            reply = "Use Send an enquiry to share your event details. The Luma team will follow up with the next steps."
        elif words.intersection({"service", "services", "website", "launch", "off-site", "offsite", "celebration", "celebrations"}):
            reply = "Luma plans product launches, company off-sites, and private celebrations — from strategy and creative direction through production and guest experience."
        else:
            reply = "I can help you plan an event, request a booking, send an enquiry, or generate an illustrative estimate. What would you like to explore?"

        return Response(
            {
                "reply": reply,
                "suggestions": ["Plan an event", "Book an event", "Get an estimate"],
            }
        )
