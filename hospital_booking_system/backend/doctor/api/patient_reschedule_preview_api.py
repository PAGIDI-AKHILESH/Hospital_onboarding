from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.utils import timezone

from doctor.models import Appointment


class PatientReschedulePreviewAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, appointment_id):
        try:
            appointment = Appointment.objects.select_related(
                "appointment_slot__doctor__department__hospital"
            ).get(id=appointment_id)
        except Appointment.DoesNotExist:
            return Response(
                {"error": "Appointment not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Ownership check
        if appointment.patient_phone != request.user.username:
            return Response(
                {"error": "Unauthorized"},
                status=status.HTTP_403_FORBIDDEN
            )

        # Only future appointments can be rescheduled
        slot = appointment.appointment_slot
        if slot.date < timezone.localdate():
            return Response(
                {"error": "Past appointments cannot be rescheduled"},
                status=status.HTTP_400_BAD_REQUEST
            )

        doctor = slot.doctor
        hospital = doctor.department.hospital

        data = {
            "appointment_id": appointment.id,
            "reschedulable": True,

            "current_slot": {
                "date": slot.date,
                "start_time": slot.start_time,
                "end_time": slot.end_time,
            },

            "doctor": {
                "id": doctor.id,
                "name": str(doctor),
            },

            "hospital": {
                "name": hospital.name,
            },

            "next_step": "FETCH_AVAILABLE_SLOTS"
        }

        return Response(data)
