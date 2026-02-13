from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from doctor.models import Doctor
from doctor.services.slot_generator import generate_slots_for_doctor


ROLLING_DAYS = 7  # Maintain slots for next 7 days


class Command(BaseCommand):
    help = "Automatically generate appointment slots for the next 7 days for all doctors"

    def handle(self, *args, **options):
        today = timezone.localdate()
        end_date = today + timedelta(days=ROLLING_DAYS)

        self.stdout.write(
            self.style.SUCCESS(
                f"Generating slots from {today} to {end_date}"
            )
        )

        doctors = Doctor.objects.all()

        for doctor in doctors:
            for day_offset in range(ROLLING_DAYS + 1):
                target_date = today + timedelta(days=day_offset)
                generate_slots_for_doctor(doctor, target_date)

        self.stdout.write(
            self.style.SUCCESS("Rolling slot generation completed successfully")
        )
