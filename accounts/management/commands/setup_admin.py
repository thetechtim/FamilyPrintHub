from django.contrib.auth import get_user_model
from django.core.management import BaseCommand, call_command


class Command(BaseCommand):
    help = "Legt beim ersten Start ein Administratorkonto an."

    def handle(self, *args, **options):
        if get_user_model().objects.filter(is_superuser=True, is_active=True).exists():
            self.stdout.write("Ein aktives Administratorkonto ist bereits vorhanden.")
            return
        self.stdout.write("Bitte jetzt das Administratorkonto anlegen.")
        call_command("createsuperuser")
