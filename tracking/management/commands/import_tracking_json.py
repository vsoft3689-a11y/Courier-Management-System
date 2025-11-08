from django.core.management.base import BaseCommand
from tracking.utils import import_json_to_db


class Command(BaseCommand):
    help = 'Import tracking/data/tracking_data.json into the database (upsert).'

    def add_arguments(self, parser):
        parser.add_argument('--path', type=str, default=None, help='Path to a JSON file to import')

    def handle(self, *args, **options):
        path = options.get('path')
        result = import_json_to_db(path)
        self.stdout.write(self.style.SUCCESS(f"Import completed. Created: {result.get('created')}, Updated: {result.get('updated')}"))
