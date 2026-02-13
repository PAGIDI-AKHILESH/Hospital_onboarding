from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import PatientOTP


class Command(BaseCommand):
    help = "Delete expired and old OTP records"

    def handle(self, *args, **options):
        cutoff_time = timezone.now() - timezone.timedelta(minutes=15)

        deleted_count, _ = PatientOTP.objects.filter(
            created_at__lt=cutoff_time
        ).delete()

        self.stdout.write(
            self.style.SUCCESS(
                f"Deleted {deleted_count} expired OTP records"
            )
        )
