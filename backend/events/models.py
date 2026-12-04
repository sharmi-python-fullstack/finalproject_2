import uuid

from django.db import models


def booking_reference():
    return f"LUMA-{uuid.uuid4().hex[:8].upper()}"


class EventInquiry(models.Model):
    """A planning request submitted from the public landing page."""

    class Status(models.TextChoices):
        NEW = "new", "New"
        REVIEWING = "reviewing", "Reviewing"
        CONTACTED = "contacted", "Contacted"
        CONVERTED = "converted", "Converted to booking"
        CLOSED = "closed", "Closed"

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone_number = models.CharField(max_length=30, blank=True)
    event_type = models.CharField(max_length=120)
    guest_count = models.PositiveIntegerField()
    event_date = models.DateField(null=True, blank=True)
    event_time = models.TimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.event_type} — {self.name}"


class EventBooking(models.Model):
    """A booking request created through the booking assistant."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending confirmation"
        CONFIRMED = "confirmed", "Confirmed"
        DECLINED = "declined", "Declined"

    class PaymentPreference(models.TextChoices):
        CARD = "card", "Credit / debit card"
        UPI = "upi", "UPI"
        NET_BANKING = "net_banking", "Net banking"
        BANK_TRANSFER = "bank_transfer", "Bank transfer"
        PAY_IN_PERSON = "pay_in_person", "Pay in person"

    class PaymentStatus(models.TextChoices):
        LOCKED = "locked", "Available after confirmation"
        AWAITING = "awaiting", "Awaiting payment"
        REQUESTED = "requested", "Payment method selected"
        PAID = "paid", "Paid"
        FAILED = "failed", "Payment failed"

    reference = models.CharField(max_length=24, unique=True, default=booking_reference, editable=False)
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone_number = models.CharField(max_length=30, blank=True)
    event_type = models.CharField(max_length=120)
    guest_count = models.PositiveIntegerField()
    event_date = models.DateField()
    event_time = models.TimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    estimated_total = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    payment_preference = models.CharField(max_length=20, choices=PaymentPreference.choices, default=PaymentPreference.CARD)
    payment_status = models.CharField(max_length=12, choices=PaymentStatus.choices, default=PaymentStatus.LOCKED)
    booking_received_email_sent_at = models.DateTimeField(null=True, blank=True)
    confirmation_email_sent_at = models.DateTimeField(null=True, blank=True)
    payment_receipt_email_sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reference} — {self.event_type}"


class WebsiteText(models.Model):
    """Small database-backed CMS entries for public website copy and contact details."""

    key = models.SlugField(max_length=80, unique=True)
    label = models.CharField(max_length=120)
    value = models.TextField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["key"]
        verbose_name = "website text"
        verbose_name_plural = "website text"

    def __str__(self):
        return self.label
