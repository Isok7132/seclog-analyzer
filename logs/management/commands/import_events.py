import csv
from datetime import datetime

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from logs.constants import EVENT_TYPE_LABELS, SEVERITY_LABELS
from logs.models import SecurityEvent


class Command(BaseCommand):
    help = "CSV файлынан қауіпсіздік оқиғаларын базаға жүктейді"

    def add_arguments(self, parser):
        parser.add_argument("csv_path", help="CSV файлының жолы")
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Жүктеуден бұрын бар оқиғаларды өшіру"
        )

    def handle(self, *args, **options):
        if options["clear"]:
            deleted, _ = SecurityEvent.objects.all().delete()
            self.stdout.write(f"Өшірілді: {deleted}")

        events = []

        try:
            with open(
                options["csv_path"],
                newline="",
                encoding="utf-8-sig"
            ) as f:
                for line_no, row in enumerate(csv.DictReader(f), start=2):

                    if row["event_type"] not in EVENT_TYPE_LABELS:
                        continue

                    if row["severity"] not in SEVERITY_LABELS:
                        continue

                    naive = datetime.strptime(
                        row["timestamp"],
                        "%Y-%m-%d %H:%M:%S"
                    )

                    events.append(
                        SecurityEvent(
                            timestamp=timezone.make_aware(naive),
                            source_ip=row["source_ip"],
                            username=row["username"],
                            event_type=row["event_type"],
                            severity=row["severity"],
                            message=row["message"],
                        )
                    )

        except FileNotFoundError as exc:
            raise CommandError(
                f"Файл табылмады: {options['csv_path']}"
            ) from exc

        except (KeyError, ValueError) as exc:
            raise CommandError(
                f"CSV форматы қате: {exc}"
            ) from exc

        SecurityEvent.objects.bulk_create(events, batch_size=500)

        self.stdout.write(
            self.style.SUCCESS(f"Жүктелді: {len(events)} оқиға")
        )