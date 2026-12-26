import secrets

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.access.catalogue import Plan, Role
from apps.identity.models import User
from apps.tenancy.models import Membership, Organization

ORGANIZATIONS = {"Harbour Supply Group": Plan.ENTERPRISE, "Atelier Field Services": Plan.EVOLVE}
PEOPLE = {
    "owner@example.test": ("Camille Laurent", Role.OWNER),
    "manager@example.test": ("Marco Bianchi", Role.MANAGER),
    "member@example.test": ("Lena Vogt", Role.MEMBER),
}


class Command(BaseCommand):
    help = "Create fictional local organizations and people. Refuses to run outside DEBUG."

    def add_arguments(self, parser):
        parser.add_argument("--password", help="Shared demo password. Generated when omitted.")

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Demo data is for local development only.")
        password = options["password"] or secrets.token_urlsafe(12)
        organizations = [
            Organization.objects.get_or_create(name=name, defaults={"plan": plan})[0]
            for name, plan in ORGANIZATIONS.items()
        ]
        for email, (name, role) in PEOPLE.items():
            user, _ = User.objects.get_or_create(email=email, defaults={"display_name": name})
            user.set_password(password)
            user.save()
            # Only the owner belongs to both, so switching and isolation can be seen locally.
            for organization in organizations if role == Role.OWNER else organizations[:1]:
                Membership.objects.get_or_create(
                    organization=organization, user=user, defaults={"role": role}
                )
        self.stdout.write(f"Sign in as {', '.join(PEOPLE)} with password: {password}")
