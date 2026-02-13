from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
from django.utils import timezone

from accounts.models import PatientProfile
from doctor.models import Appointment
from common.notifications.service import notify
from common.notifications.events import APPOINTMENT_CANCELLED
from common.audit.service import log_action
from common.permissions import IsPatient


class PatientCancelAppointmentAPIView(APIView):
    """
    Patient API: Cancel an appointment
    """
    permission_classes = [IsPatient]
    def post(self, request, appointment_id):
        if not request.user.is_authenticated:
            return Response(
                {"error": "Authentication required"},
                status=status.HTTP_401_UNAUTHORIZED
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

        # Ownership check (by phone)
        if appointment.patient_phone != patient_profile.phone:
            return Response(
                {"error": "You are not allowed to cancel this appointment"},
                status=status.HTTP_403_FORBIDDEN
            )

        # Status check
        if appointment.status == "CANCELLED":
            return Response(
                {"error": "Appointment already cancelled"},
                status=status.HTTP_400_BAD_REQUEST
            )

        slot = appointment.appointment_slot
        today = timezone.localdate()

        # Time check (only future appointments)
        if slot.date < today:
            return Response(
                {"error": "Past appointments cannot be cancelled"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Perform cancellation safely
        with transaction.atomic():
            appointment.status = "CANCELLED"
            appointment.save(update_fields=["status"])

            # Decrement slot bookings safely
            if slot.current_bookings > 0:
                slot.current_bookings -= 1
                slot.save(update_fields=["current_bookings"])
        
        notify(
            event_type=APPOINTMENT_CANCELLED,
            payload={
                "appointment_id": appointment.id,
                "doctor": str(appointment.appointment_slot.doctor),
                "date": str(appointment.appointment_slot.date),
                "patient_name": appointment.patient_name,
            }
        )
        log_action(
            actor=request.user,
            action="CANCEL_APPOINTMENT",
            entity_type="Appointment",
            entity_id=appointment.id,
            metadata={
                "reason": "Cancelled by patient"
            }
        )


        return Response(
            {"message": "Appointment cancelled successfully"},
            status=status.HTTP_200_OK
        )
