from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("events", "0006_payment_receipt_email")]

    operations = [
        migrations.AddField(
            model_name="eventbooking",
            name="booking_received_email_sent_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
