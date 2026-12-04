from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("events", "0005_presentation_content")]

    operations = [
        migrations.AddField(
            model_name="eventbooking",
            name="payment_receipt_email_sent_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
