from django.core.management.base import BaseCommand
from core.services.demo_generator import run_demo_setup

class Command(BaseCommand):
    help = 'Populates database with synthetic eDNA demonstration dataset and runs full analysis pipeline'

    def handle(self, *args, **options):
        self.stdout.write("Initializing eDNA Biodiversity Intelligence Demo Setup...")
        run_demo_setup()
        self.stdout.write(self.style.SUCCESS("Demo setup completed successfully!"))
