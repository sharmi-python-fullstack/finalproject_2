import json
from urllib.error import URLError
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone


def deliver_email(subject, message, recipient):
    """Use Brevo or Resend HTTPS APIs in production; retain SMTP for local use."""
    if settings.BREVO_API_KEY and settings.BREVO_SENDER_EMAIL:
        request = Request(
            "https://api.brevo.com/v3/smtp/email",
            data=json.dumps({
                "sender": {
                    "name": settings.BREVO_SENDER_NAME,
                    "email": settings.BREVO_SENDER_EMAIL,
                },
                "to": [{"email": recipient}],
                "subject": subject,
                "textContent": message,
            }).encode("utf-8"),
            headers={
                "api-key": settings.BREVO_API_KEY,
                "accept": "application/json",
                "content-type": "application/json",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=10) as response:
                return 200 <= response.status < 300
        except (URLError, TimeoutError):
            return False

    if settings.RESEND_API_KEY:
        request = Request(
            "https://api.resend.com/emails",
            data=json.dumps({
                "from": settings.DEFAULT_FROM_EMAIL,
                "to": [recipient],
                "subject": subject,
                "text": message,
            }).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {settings.RESEND_API_KEY}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=10) as response:
                return 200 <= response.status < 300
        except (URLError, TimeoutError):
            return False

    return bool(send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        fail_silently=True,
    ))


def send_inquiry_thank_you(inquiry):
    """Thank a visitor without making the public form fail when mail is unavailable."""
    deliver_email(
        "We received your Luma Gatherings enquiry",
        (
            f"Hi {inquiry.name},\n\n"
            "Thank you for contacting Luma Gatherings. We have received your enquiry and will be in touch soon.\n\n"
            f"Event: {inquiry.event_type}\nGuests: {inquiry.guest_count}\n"
            f"Preferred date: {inquiry.event_date or 'To be confirmed'}\n\n"
            "Warmly,\nLuma Gatherings"
        ),
        inquiry.email,
    )


def send_booking_received(booking):
    """Acknowledge every submitted booking request before staff review it."""
    if booking.booking_received_email_sent_at or not booking.email:
        return False

    event_time = booking.event_time.strftime("%I:%M %p") if booking.event_time else "To be confirmed"
    sent = deliver_email(
        f"We received your Luma booking request — {booking.reference}",
        (
            f"Hi {booking.name},\n\n"
            "Thank you for submitting your event booking request. Our team will review availability "
            "and contact you with the next steps.\n\n"
            f"Booking reference: {booking.reference}\n"
            f"Event: {booking.event_type}\n"
            f"Date: {booking.event_date}\n"
            f"Time: {event_time}\n"
            f"Guest occupancy: {booking.guest_count}\n"
            f"Contact phone: {booking.phone_number or 'Not provided'}\n\n"
            "This is a booking request, not a confirmed reservation. Payment will become available "
            "after the Luma Gatherings team confirms your booking.\n\n"
            "Warmly,\nLuma Gatherings"
        ),
        booking.email,
    )
    if sent:
        booking.booking_received_email_sent_at = timezone.now()
        booking.save(update_fields=["booking_received_email_sent_at"])
    return bool(sent)


def send_booking_confirmation(booking):
    """Send one booking confirmation email once the administrator confirms availability."""
    if booking.confirmation_email_sent_at or not booking.email:
        return False

    event_time = booking.event_time.strftime("%I:%M %p") if booking.event_time else "To be confirmed"
    total = f"{booking.estimated_total:,.2f}" if booking.estimated_total is not None else "To be confirmed"
    sent = deliver_email(
        f"Your Luma booking is confirmed — {booking.reference}",
        (
            f"Hi {booking.name},\n\n"
            "Your event booking has been confirmed by the Luma Gatherings team.\n\n"
            f"Booking reference: {booking.reference}\n"
            f"Event: {booking.event_type}\n"
            f"Date: {booking.event_date}\n"
            f"Time: {event_time}\n"
            f"Guest occupancy: {booking.guest_count}\n"
            f"Contact phone: {booking.phone_number or 'Not provided'}\n"
            f"Estimated event total: {total}\n"
            f"Preferred payment method: {booking.get_payment_preference_display()}\n\n"
            "Payment options are now available in the booking assistant using your reference and email address.\n\n"
            "Warmly,\nLuma Gatherings"
        ),
        booking.email,
    )
    if sent:
        booking.confirmation_email_sent_at = timezone.now()
        booking.save(update_fields=["confirmation_email_sent_at"])
    return bool(sent)


def send_payment_receipt(booking):
    """Confirm a verified payment once, after staff marks it as paid."""
    if booking.payment_receipt_email_sent_at or not booking.email:
        return False

    event_time = booking.event_time.strftime("%I:%M %p") if booking.event_time else "To be confirmed"
    total = f"{booking.estimated_total:,.2f}" if booking.estimated_total is not None else "To be confirmed"
    sent = deliver_email(
        f"Payment received — Luma booking {booking.reference}",
        (
            f"Hi {booking.name},\n\n"
            "Thank you. We have received your payment for the event below.\n\n"
            f"Booking reference: {booking.reference}\n"
            f"Event: {booking.event_type}\n"
            f"Date: {booking.event_date}\n"
            f"Time: {event_time}\n"
            f"Guest occupancy: {booking.guest_count}\n"
            f"Payment amount: {total}\n"
            f"Payment method: {booking.get_payment_preference_display()}\n\n"
            "Our team will contact you with the next planning steps.\n\n"
            "Warmly,\nLuma Gatherings"
        ),
        booking.email,
    )
    if sent:
        booking.payment_receipt_email_sent_at = timezone.now()
        booking.save(update_fields=["payment_receipt_email_sent_at"])
    return bool(sent)
