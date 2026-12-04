import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Creates the first admin from private environment variables when one is not present."

    def handle(self, *args, **options):
        user_model = get_user_model()
        
        # Create or update 'sharmi' user (hardcoded for production)
        sharmi_user, sharmi_created = user_model.objects.get_or_create(
            username="sharmi",
            defaults={"email": "sharminelofar786@gmail.com", "is_staff": True, "is_superuser": True},
        )
        
        if sharmi_created:
            sharmi_user.set_password("sharmi@12345")
            sharmi_user.save(update_fields=["password"])
            self.stdout.write("Sharmi admin user created.")
        elif not sharmi_user.is_staff or not sharmi_user.is_superuser:
            sharmi_user.is_staff = True
            sharmi_user.is_superuser = True
            sharmi_user.set_password("sharmi@12345")
            sharmi_user.save(update_fields=["is_staff", "is_superuser", "password"])
            self.stdout.write("Sharmi user updated to admin with new password.")
        else:
            # Update password even if user exists
            sharmi_user.set_password("sharmi@12345")
            sharmi_user.save(update_fields=["password"])
            self.stdout.write("Sharmi admin user password updated.")
        
        # Original ensure_admin logic for environment-based admin
        username = os.environ.get("ADMIN_SETUP_USERNAME", "").strip()
        email = os.environ.get("ADMIN_SETUP_EMAIL", "").strip()
        password = os.environ.get("ADMIN_SETUP_PASSWORD", "")

        if not all([username, email, password]):
            self.stdout.write("Additional admin bootstrap skipped: setup variables are not configured.")
            return

        user, created = user_model.objects.get_or_create(
            username=username,
            defaults={"email": email, "is_staff": True, "is_superuser": True},
        )

        if created:
            user.set_password(password)
            user.save(update_fields=["password"])
            self.stdout.write(f"Admin user '{username}' created.")
            return

        if not user.is_staff or not user.is_superuser:
            user.is_staff = True
            user.is_superuser = True
            user.save(update_fields=["is_staff", "is_superuser"])
            self.stdout.write(f"Existing user '{username}' granted administrator access.")
        else:
            self.stdout.write(f"Admin user '{username}' already exists; no password changes made.")
