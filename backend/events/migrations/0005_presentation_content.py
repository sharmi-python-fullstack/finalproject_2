from django.db import migrations


PRESENTATION_TEXT = {
    "nav_home": ("Navigation: Home", "Home"),
    "nav_about": ("Navigation: About", "About us"),
    "nav_corporate": ("Navigation: Corporate", "Corporate events"),
    "nav_weddings": ("Navigation: Weddings", "Wedding events"),
    "nav_celebrations": ("Navigation: Celebrations", "Private celebrations"),
    "nav_services": ("Navigation: Services", "Services"),
    "nav_gallery": ("Navigation: Gallery", "Gallery"),
    "nav_contact": ("Navigation: Contact", "Contact us"),
    "slide_cta": ("Hero carousel: Button", "Request a quote"),
    "slide_1_eyebrow": ("Hero slide 1: Eyebrow", "Elegant celebrations"),
    "slide_1_title": ("Hero slide 1: Title", "Wedding events, beautifully orchestrated."),
    "slide_1_copy": ("Hero slide 1: Description", "From venue styling to guest flow, we make each detail feel effortless."),
    "slide_2_eyebrow": ("Hero slide 2: Eyebrow", "Impactful gatherings"),
    "slide_2_title": ("Hero slide 2: Title", "Corporate moments with real momentum."),
    "slide_2_copy": ("Hero slide 2: Description", "Launches, conferences and off-sites produced with clarity, energy and control."),
    "slide_3_eyebrow": ("Hero slide 3: Eyebrow", "Milestones made memorable"),
    "slide_3_title": ("Hero slide 3: Title", "Private celebrations with a point of view."),
    "slide_3_copy": ("Hero slide 3: Description", "Birthdays, anniversaries and get-togethers crafted around the people in the room."),
}


def create_presentation_text(apps, schema_editor):
    WebsiteText = apps.get_model("events", "WebsiteText")
    for key, (label, value) in PRESENTATION_TEXT.items():
        WebsiteText.objects.get_or_create(key=key, defaults={"label": label, "value": value})


class Migration(migrations.Migration):
    dependencies = [("events", "0004_event_contact_and_email_fields")]

    operations = [migrations.RunPython(create_presentation_text, migrations.RunPython.noop)]
