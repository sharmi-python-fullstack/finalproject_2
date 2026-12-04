import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Creates the first admin from private environment variables when one is not present."

    def handle(self, *args, **options):
        username = os.environ.get("ADMIN_SETUP_USERNAME", "").strip()
        email = os.environ.get("ADMIN_SETUP_EMAIL", "").strip()
        password = os.environ.get("ADMIN_SETUP_PASSWORD", "")

        if not all([username, email, password]):
            self.stdout.write("Admin bootstrap skipped: setup variables are not configured.")
            return

        user_model = get_user_model()
        user, created = user_model.objects.get_or_create(
            username=username,
            defaults={"email": email, "is_staff": True, "is_superuser": True},
        )

        if created:
            user.set_password(password)
            user.save(update_fields=["password"])
            self.stdout.write("Admin user created.")
            return

        if not user.is_staff or not user.is_superuser:
            user.is_staff = True
            user.is_superuser = True
            user.save(update_fields=["is_staff", "is_superuser"])
            self.stdout.write("Existing user granted administrator access.")
        else:
            self.stdout.write("Admin user already exists; no password changes made.")
