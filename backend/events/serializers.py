from rest_framework import serializers

from .models import EventBooking, EventInquiry


class EventInquirySerializer(serializers.ModelSerializer):
    class Meta:
        model = EventInquiry
        fields = (
            "id",
            "name",
            "email",
            "phone_number",
            "event_type",
            "guest_count",
            "event_date",
            "event_time",
            "notes",
            "status",
            "created_at",
        )
        read_only_fields = ("id", "status", "created_at")


class EventBookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventBooking
        fields = (
            "id",
            "reference",
            "name",
            "email",
            "phone_number",
            "event_type",
            "guest_count",
            "event_date",
            "event_time",
            "notes",
            "estimated_total",
            "status",
            "payment_preference",
            "payment_status",
            "confirmation_email_sent_at",
            "payment_receipt_email_sent_at",
            "created_at",
        )
        read_only_fields = ("id", "reference", "status", "payment_status", "confirmation_email_sent_at", "payment_receipt_email_sent_at", "created_at")
