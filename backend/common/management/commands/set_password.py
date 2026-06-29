"""Set (or reset) a user's password so they can log in with email + password.

Optionally creates the user if it doesn't exist. Intended for admins who
manage their own users.

Examples:
    python manage.py set_password user@example.com 's3cret'
    python manage.py set_password new@example.com 's3cret' --create
"""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

User = get_user_model()


class Command(BaseCommand):
    help = "Set a user's password (email + password login). Use --create to make the user."

    def add_arguments(self, parser):
        parser.add_argument("email", help="Email of the user")
        parser.add_argument("password", help="New password to set")
        parser.add_argument(
            "--create",
            action="store_true",
            help="Create the user if it doesn't exist.",
        )

    def handle(self, *args, **options):
        email = options["email"].lower()
        password = options["password"]
        create = options["create"]

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            if not create:
                raise CommandError(
                    f"No user with email {email!r}. Re-run with --create to make one."
                )
            user = User.objects.create(email=email, is_active=True)
            self.stdout.write(self.style.SUCCESS(f"Created user {email}"))

        user.set_password(password)
        user.is_active = True
        user.save()
        self.stdout.write(
            self.style.SUCCESS(f"Password set for {email}. They can now log in with email + password.")
        )
