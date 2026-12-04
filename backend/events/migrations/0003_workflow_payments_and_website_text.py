import django.db.models.deletion
from django.db import migrations, models


DEFAULT_TEXT = {
    "site_name": ("Site name", "Luma Gatherings"),
    "nav_approach": ("Navigation: Approach", "Approach"),
    "nav_formats": ("Navigation: Event formats", "Event formats"),
    "nav_cta": ("Navigation: CTA", "Start a conversation"),
    "hero_eyebrow": ("Hero: Eyebrow", "Independent event studio"),
    "hero_title": ("Hero: Title", "Make it a moment"),
    "hero_emphasis": ("Hero: Emphasis", "worth gathering for."),
    "hero_copy": ("Hero: Description", "Luma brings bold ideas and calm, meticulous production to gatherings people want to stay in."),
    "hero_primary_cta": ("Hero: Primary button", "Plan an event"),
    "hero_secondary_cta": ("Hero: Secondary button", "Explore our work"),
    "intro_label": ("Introduction: Label", "The Luma way"),
    "intro_headline": ("Introduction: Headline", "We shape the energy in a room - so every guest feels they are exactly where they should be."),
    "intro_copy": ("Introduction: Description", "From a first sketch to the last detail, our small, senior team pairs expressive creative with practical precision."),
    "intro_cta": ("Introduction: CTA", "Meet us at the table"),
    "services_label": ("Services: Label", "How we work"),
    "services_title": ("Services: Heading", "One connected team. Every moving piece."),
    "service_1_title": ("Service 1: Title", "Strategy & story"),
    "service_1_copy": ("Service 1: Description", "A clear event point of view, audience journey, and creative direction."),
    "service_2_title": ("Service 2: Title", "Design & production"),
    "service_2_copy": ("Service 2: Description", "Spaces, staging, vendors, run-of-show, and all the details in between."),
    "service_3_title": ("Service 3: Title", "Guest experience"),
    "service_3_copy": ("Service 3: Description", "Thoughtful touchpoints that make arriving, gathering, and remembering effortless."),
    "formats_label": ("Formats: Label", "Gather your people"),
    "formats_title": ("Formats: Heading", "Events with a point of view."),
    "formats_copy": ("Formats: Description", "Every celebration starts somewhere. Here are a few ways we can make yours feel unmistakably you."),
    "event_1_tag": ("Event format 1: Category", "Brand experience"),
    "event_1_title": ("Event format 1: Title", "Product launches"),
    "event_1_copy": ("Event format 1: Description", "High-energy reveals built for press, partners, and social momentum."),
    "event_2_tag": ("Event format 2: Category", "Team culture"),
    "event_2_title": ("Event format 2: Title", "Company off-sites"),
    "event_2_copy": ("Event format 2: Description", "Focused, memorable gatherings that get teams out of the ordinary."),
    "event_3_tag": ("Event format 3: Category", "Social occasions"),
    "event_3_title": ("Event format 3: Title", "Private celebrations"),
    "event_3_copy": ("Event format 3: Description", "Intimate dinners and milestone moments with every detail considered."),
    "inquiry_label": ("Inquiry: Label", "Your next gathering"),
    "inquiry_title": ("Inquiry: Heading", "Tell us what"),
    "inquiry_emphasis": ("Inquiry: Heading emphasis", "you are imagining."),
    "inquiry_copy": ("Inquiry: Description", "Share a few details, and we will be in touch to explore what it could become."),
    "inquiry_button": ("Inquiry: Submit button", "Send inquiry"),
    "footer_copy": ("Footer: Description", "For people who believe the best things happen when we come together."),
    "whatsapp_number": ("WhatsApp number", "919000000000"),
    "whatsapp_message": ("WhatsApp opening message", "Hello Luma, I would like to plan an event."),
    "customer_care_number": ("Customer care phone number", "+91 90000 00000"),
    "customer_care_label": ("Customer care label", "Customer care"),
    "assistant_greeting": ("Booking assistant: Greeting", "Hi, I'm Luma's booking assistant. I can help with this website, event bookings, enquiries, and estimates."),
    "assistant_scope": ("Booking assistant: Scope label", "Event bookings only"),
    "assistant_plan": ("Booking assistant: Enquiry option", "Send an enquiry"),
    "assistant_book": ("Booking assistant: Booking option", "Book an event"),
    "assistant_estimate": ("Booking assistant: Estimate option", "Get an estimate"),
    "assistant_payment": ("Booking assistant: Payment option", "Pay confirmed booking"),
}


def create_default_text(apps, schema_editor):
    WebsiteText = apps.get_model("events", "WebsiteText")
    for key, (label, value) in DEFAULT_TEXT.items():
        WebsiteText.objects.get_or_create(key=key, defaults={"label": label, "value": value})


class Migration(migrations.Migration):
    dependencies = [("events", "0002_eventbooking")]

    operations = [
        migrations.AddField(
            model_name="eventinquiry",
            name="status",
            field=models.CharField(choices=[("new", "New"), ("reviewing", "Reviewing"), ("contacted", "Contacted"), ("converted", "Converted to booking"), ("closed", "Closed")], default="new", max_length=12),
        ),
        migrations.AddField(
            model_name="eventbooking",
            name="payment_preference",
            field=models.CharField(choices=[("card", "Credit / debit card"), ("upi", "UPI"), ("net_banking", "Net banking"), ("bank_transfer", "Bank transfer"), ("pay_in_person", "Pay in person")], default="card", max_length=20),
        ),
        migrations.AddField(
            model_name="eventbooking",
            name="payment_status",
            field=models.CharField(choices=[("locked", "Available after confirmation"), ("awaiting", "Awaiting payment"), ("requested", "Payment method selected"), ("paid", "Paid"), ("failed", "Payment failed")], default="locked", max_length=12),
        ),
        migrations.CreateModel(
            name="WebsiteText",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("key", models.SlugField(max_length=80, unique=True)),
                ("label", models.CharField(max_length=120)),
                ("value", models.TextField()),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"verbose_name": "website text", "verbose_name_plural": "website text", "ordering": ["key"]},
        ),
        migrations.RunPython(create_default_text, migrations.RunPython.noop),
    ]
