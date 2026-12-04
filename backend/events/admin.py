from django.contrib import admin

from .models import EventBooking, EventInquiry, WebsiteText
from .notifications import send_booking_confirmation, send_payment_receipt


@admin.register(EventInquiry)
class EventInquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "event_type", "event_date", "guest_count", "status", "created_at")
    list_editable = ("status",)
    list_filter = ("event_type", "created_at")
    search_fields = ("name", "email", "event_type")
    actions = ("mark_as_reviewing", "mark_as_contacted", "mark_as_converted", "mark_as_closed")

    @admin.action(description="Mark selected enquiries as reviewing")
    def mark_as_reviewing(self, request, queryset):
        queryset.update(status=EventInquiry.Status.REVIEWING)

    @admin.action(description="Mark selected enquiries as contacted")
    def mark_as_contacted(self, request, queryset):
        queryset.update(status=EventInquiry.Status.CONTACTED)

    @admin.action(description="Mark selected enquiries as converted to booking")
    def mark_as_converted(self, request, queryset):
        queryset.update(status=EventInquiry.Status.CONVERTED)

    @admin.action(description="Mark selected enquiries as closed")
    def mark_as_closed(self, request, queryset):
        queryset.update(status=EventInquiry.Status.CLOSED)


@admin.register(EventBooking)
class EventBookingAdmin(admin.ModelAdmin):
    list_display = ("reference", "name", "event_type", "event_date", "event_time", "guest_count", "status", "payment_preference", "payment_status")
    list_editable = ("status", "payment_status")
    list_filter = ("status", "payment_status", "payment_preference", "event_type")
    search_fields = ("reference", "name", "email", "event_type")
    readonly_fields = ("reference", "created_at", "booking_received_email_sent_at", "confirmation_email_sent_at", "payment_receipt_email_sent_at")
    actions = ("mark_as_confirmed", "mark_as_declined", "mark_as_paid")

    @admin.action(description="Mark selected booking requests as confirmed")
    def mark_as_confirmed(self, request, queryset):
        bookings = list(queryset)
        updated = queryset.update(status=EventBooking.Status.CONFIRMED, payment_status=EventBooking.PaymentStatus.AWAITING)
        for booking in bookings:
            booking.status = EventBooking.Status.CONFIRMED
            booking.payment_status = EventBooking.PaymentStatus.AWAITING
            send_booking_confirmation(booking)
        self.message_user(request, f"{updated} booking request(s) confirmed.")

    def save_model(self, request, obj, form, change):
        previous = EventBooking.objects.filter(pk=obj.pk).first() if change else None
        previously_confirmed = bool(previous and previous.status == EventBooking.Status.CONFIRMED)
        previously_paid = bool(previous and previous.payment_status == EventBooking.PaymentStatus.PAID)
        if obj.status == EventBooking.Status.CONFIRMED and obj.payment_status == EventBooking.PaymentStatus.LOCKED:
            obj.payment_status = EventBooking.PaymentStatus.AWAITING
        super().save_model(request, obj, form, change)
        if obj.status == EventBooking.Status.CONFIRMED and not previously_confirmed:
            send_booking_confirmation(obj)
        if obj.payment_status == EventBooking.PaymentStatus.PAID and not previously_paid:
            send_payment_receipt(obj)

    @admin.action(description="Mark selected booking requests as declined")
    def mark_as_declined(self, request, queryset):
        updated = queryset.update(status=EventBooking.Status.DECLINED)
        self.message_user(request, f"{updated} booking request(s) declined.")

    @admin.action(description="Mark selected booking payments as received")
    def mark_as_paid(self, request, queryset):
        bookings = list(queryset)
        updated = queryset.update(payment_status=EventBooking.PaymentStatus.PAID)
        for booking in bookings:
            booking.payment_status = EventBooking.PaymentStatus.PAID
            send_payment_receipt(booking)
        self.message_user(request, f"{updated} payment(s) marked as received.")


@admin.register(WebsiteText)
class WebsiteTextAdmin(admin.ModelAdmin):
    list_display = ("label", "key", "short_value", "updated_at")
    search_fields = ("key", "label", "value")
    readonly_fields = ("updated_at",)

    @admin.display(description="Text preview")
    def short_value(self, obj):
        return obj.value[:90] + ("..." if len(obj.value) > 90 else "")
