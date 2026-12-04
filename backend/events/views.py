from decimal import Decimal
import logging
import os

from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import EventBooking, EventInquiry, WebsiteText
from .notifications import send_booking_received, send_inquiry_thank_you, send_payment_receipt
from .serializers import EventBookingSerializer, EventInquirySerializer

# Razorpay integration
try:
    import razorpay
    RAZORPAY_AVAILABLE = True
except ImportError:
    RAZORPAY_AVAILABLE = False


logger = logging.getLogger(__name__)


def razorpay_credentials():
    """Read Render environment values without retaining accidental whitespace."""
    return (
        os.environ.get("RAZORPAY_KEY_ID", "").strip(),
        os.environ.get("RAZORPAY_KEY_SECRET", "").strip(),
    )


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
        booking = serializer.save(estimated_total=estimate["estimated_total"])
        send_booking_received(booking)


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


class RazorpayOrderView(APIView):
    """Create a Razorpay order for payment."""

    def post(self, request):
        try:
            if not RAZORPAY_AVAILABLE:
                return Response(
                    {"detail": "Razorpay is not configured. Install razorpay package."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )

            reference = str(request.data.get("reference", "")).strip().upper()
            email = str(request.data.get("email", "")).strip().lower()
            payment_method = str(request.data.get("payment_method", "card")).strip()

            try:
                booking = EventBooking.objects.get(reference=reference, email__iexact=email)
            except EventBooking.DoesNotExist:
                return Response(
                    {"detail": "Booking not found."},
                    status=status.HTTP_404_NOT_FOUND
                )

            if booking.status != EventBooking.Status.CONFIRMED:
                return Response(
                    {"detail": "Booking must be confirmed before payment."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if booking.payment_status == EventBooking.PaymentStatus.PAID:
                return Response(
                    {"detail": "This booking has already been paid."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Initialize Razorpay client
            razorpay_key, razorpay_secret = razorpay_credentials()

            if not razorpay_key or not razorpay_secret:
                return Response(
                    {"detail": "Payment gateway not configured."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )

            if payment_method not in EventBooking.PaymentPreference.values:
                return Response(
                    {"detail": "Please choose a supported payment method."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Use Razorpay's standard HTTPS client and its bundled CA certificates.
            client = razorpay.Client(auth=(razorpay_key, razorpay_secret))
            client.set_app_details({"title": "Luma Gatherings", "version": "1.0"})

            # Convert to paise (smallest currency unit)
            amount_in_paise = int(booking.estimated_total * 100)

            # Create Razorpay order
            order_data = {
                "amount": amount_in_paise,
                "currency": "INR",
                "receipt": booking.reference,
                "notes": {
                    "booking_reference": booking.reference,
                    "event_type": booking.event_type,
                    "guest_count": str(booking.guest_count),
                    "customer_email": booking.email,
                }
            }
            razorpay_order = client.order.create(data=order_data)

            # Update booking payment preference
            booking.payment_preference = payment_method
            booking.payment_status = EventBooking.PaymentStatus.AWAITING
            booking.save(update_fields=['payment_preference', 'payment_status'])

            return Response({
                "order_id": razorpay_order['id'],
                "amount": float(booking.estimated_total),
                "currency": "INR",
                "key_id": razorpay_key,
                "booking_reference": booking.reference,
                "customer_name": booking.name,
                "customer_email": booking.email,
                "customer_phone": booking.phone_number or "",
                "event_type": booking.event_type,
                "event_date": str(booking.event_date),
            })

        except razorpay.errors.BadRequestError:
            logger.warning("Razorpay rejected the order request for booking %s.", reference)
            return Response(
                {"detail": "Razorpay could not authenticate this payment request. Please contact Luma support."},
                status=status.HTTP_502_BAD_GATEWAY,
            )
        except Exception:
            logger.exception("Could not create Razorpay order for booking %s.", reference if "reference" in locals() else "unknown")
            return Response(
                {"detail": "We could not start the payment. Please try again or contact Luma support."},
                status=status.HTTP_502_BAD_GATEWAY,
            )


class RazorpayVerifyView(APIView):
    """Verify Razorpay payment signature."""

    def post(self, request):
        if not RAZORPAY_AVAILABLE:
            return Response(
                {"detail": "Razorpay is not configured."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        razorpay_order_id = request.data.get('razorpay_order_id')
        razorpay_payment_id = request.data.get('razorpay_payment_id')
        razorpay_signature = request.data.get('razorpay_signature')
        booking_reference = request.data.get('booking_reference')

        if not all([razorpay_order_id, razorpay_payment_id, razorpay_signature, booking_reference]):
            return Response(
                {"detail": "Missing payment verification data."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            booking = EventBooking.objects.get(reference=booking_reference)
        except EventBooking.DoesNotExist:
            return Response(
                {"detail": "Booking not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Initialize Razorpay client
        razorpay_key, razorpay_secret = razorpay_credentials()

        if not razorpay_key or not razorpay_secret:
            return Response(
                {"detail": "Payment gateway not configured."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        client = razorpay.Client(auth=(razorpay_key, razorpay_secret))

        # Verify signature
        params_dict = {
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature
        }

        try:
            client.utility.verify_payment_signature(params_dict)
            
            # Payment verified successfully
            booking.payment_status = EventBooking.PaymentStatus.PAID
            booking.save(update_fields=['payment_status'])
            send_payment_receipt(booking)

            return Response({
                "success": True,
                "message": "Payment verified successfully!",
                "booking_reference": booking.reference,
                "payment_id": razorpay_payment_id,
            })

        except razorpay.errors.SignatureVerificationError:
            booking.payment_status = EventBooking.PaymentStatus.FAILED
            booking.save(update_fields=['payment_status'])
            
            return Response(
                {"detail": "Payment verification failed. Please contact support."},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {"detail": f"Payment verification error: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
