from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
from django.utils import timezone

from accounts.models import PatientProfile
from doctor.models import Appointment, AppointmentSlot
from common.notifications.service import notify
from common.notifications.events import APPOINTMENT_RESCHEDULED


class PatientRescheduleAppointmentAPIView(APIView):
    """
    Patient API: Reschedule an appointment
    """

    def post(self, request, appointment_id):
        if not request.user.is_authenticated:
            return Response(
                {"error": "Authentication required"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        new_slot_id = request.data.get("new_slot_id")
        if not new_slot_id:
            return Response(
                {"error": "new_slot_id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get patient profile
        try:
            patient_profile = PatientProfile.objects.get(user=request.user)
        except PatientProfile.DoesNotExist:
            return Response(
                {"error": "Patient profile not found"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Fetch appointment
        try:
            appointment = Appointment.objects.select_related(
                "appointment_slot"
            ).get(id=appointment_id)
        except Appointment.DoesNotExist:
            return Response(
                {"error": "Appointment not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Ownership check
        if appointment.patient_phone != patient_profile.phone:
            return Response(
                {"error": "You are not allowed to reschedule this appointment"},
                status=status.HTTP_403_FORBIDDEN
            )

        # Status check
        if appointment.status == "CANCELLED":
            return Response(
                {"error": "Cancelled appointments cannot be rescheduled"},
                status=status.HTTP_400_BAD_REQUEST
            )

        old_slot = appointment.appointment_slot
        today = timezone.localdate()

        # Past appointment check
        if old_slot.date < today:
            return Response(
                {"error": "Past appointments cannot be rescheduled"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Fetch new slot
        try:
            new_slot = AppointmentSlot.objects.select_for_update().get(
                id=new_slot_id,
                is_active=True,
                date__gte=today
            )
        except AppointmentSlot.DoesNotExist:
            return Response(
                {"error": "Invalid or inactive new slot"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Prevent rescheduling to same slot
        if old_slot.id == new_slot.id:
            return Response(
                {"error": "New slot must be different from current slot"},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            # Check new slot availability
            if new_slot.current_bookings >= new_slot.max_bookings:
                return Response(
                    {"error": "New slot is already full"},
                    status=status.HTTP_409_CONFLICT
                )

            # Release old slot
            if old_slot.current_bookings > 0:
                old_slot.current_bookings -= 1
                old_slot.save(update_fields=["current_bookings"])

            # Book new slot
            new_slot.current_bookings += 1
            new_slot.save(update_fields=["current_bookings"])

            # Update appointment
            appointment.appointment_slot = new_slot
            appointment.save(update_fields=["appointment_slot"])

        notify(
            event_type=APPOINTMENT_RESCHEDULED,
            payload={
                "appointment_id": appointment.id,
                "old_slot_id": old_slot.id,
                "new_slot_id": new_slot.id,
                "doctor": str(new_slot.doctor),
                "date": str(new_slot.date),
                "patient_name": appointment.patient_name,
            }
        )


        return Response(
            {
                "message": "Appointment rescheduled successfully",
                "appointment_id": appointment.id,
                "old_slot_id": old_slot.id,
                "new_slot_id": new_slot.id,
            },
            status=status.HTTP_200_OK
        )
