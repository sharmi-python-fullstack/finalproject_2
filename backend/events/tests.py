from datetime import date
import os
from unittest.mock import patch

from django.test import TestCase

from .models import EventBooking
from .notifications import send_booking_received
from .views import razorpay_credentials


class BookingReceivedEmailTests(TestCase):
    def setUp(self):
        self.booking = EventBooking.objects.create(
            name="Asha Patel",
            email="asha@example.com",
            phone_number="+91 90000 00000",
            event_type="Wedding celebration",
            guest_count=120,
            event_date=date(2027, 1, 10),
        )

    @patch("events.notifications.deliver_email", return_value=True)
    def test_booking_request_email_is_sent_once(self, deliver_email):
        self.assertTrue(send_booking_received(self.booking))
        self.booking.refresh_from_db()
        self.assertIsNotNone(self.booking.booking_received_email_sent_at)
        self.assertFalse(send_booking_received(self.booking))
        self.assertEqual(deliver_email.call_count, 1)


class RazorpayConfigurationTests(TestCase):
    @patch.dict(
        os.environ,
        {
            "RAZORPAY_KEY_ID": " rzp_test_example ",
            "RAZORPAY_KEY_SECRET": " test-secret ",
        },
        clear=False,
    )
    def test_render_credentials_are_trimmed(self):
        self.assertEqual(razorpay_credentials(), ("rzp_test_example", "test-secret"))
