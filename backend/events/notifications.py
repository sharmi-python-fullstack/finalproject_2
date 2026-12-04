from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone


def send_inquiry_thank_you(inquiry):
    """Thank a visitor without making the public form fail when mail is unavailable."""
    send_mail(
        subject="We received your Luma Gatherings enquiry",
        message=(
            f"Hi {inquiry.name},\n\n"
            "Thank you for contacting Luma Gatherings. We have received your enquiry and will be in touch soon.\n\n"
            f"Event: {inquiry.event_type}\nGuests: {inquiry.guest_count}\n"
            f"Preferred date: {inquiry.event_date or 'To be confirmed'}\n\n"
            "Warmly,\nLuma Gatherings"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[inquiry.email],
        fail_silently=True,
    )


def send_booking_confirmation(booking):
    """Send one booking confirmation email once the administrator confirms availability."""
    if booking.confirmation_email_sent_at or not booking.email:
        return False

    event_time = booking.event_time.strftime("%I:%M %p") if booking.event_time else "To be confirmed"
    total = f"{booking.estimated_total:,.2f}" if booking.estimated_total is not None else "To be confirmed"
    sent = send_mail(
        subject=f"Your Luma booking is confirmed — {booking.reference}",
        message=(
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
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[booking.email],
        fail_silently=True,
    )
    if sent:
        booking.confirmation_email_sent_at = timezone.now()
        booking.save(update_fields=["confirmation_email_sent_at"])
    return bool(sent)
