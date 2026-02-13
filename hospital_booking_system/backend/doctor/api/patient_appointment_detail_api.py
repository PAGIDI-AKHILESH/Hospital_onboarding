from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from doctor.models import Appointment


class PatientAppointmentDetailAPIView(APIView):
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

        # Authorization check
        if appointment.patient_phone != request.user.username:
            return Response(
                {"error": "Unauthorized access"},
                status=status.HTTP_403_FORBIDDEN
            )

        slot = appointment.appointment_slot
        doctor = slot.doctor
        department = doctor.department
        hospital = department.hospital

        data = {
            "appointment_id": appointment.id,
            "status": appointment.status,

            "patient": {
                "name": appointment.patient_name,
                "phone": appointment.patient_phone,
                "email": appointment.patient_email,
            },

            "doctor": {
                "name": str(doctor),
                "specialty": doctor.specialty,
            },

            "hospital": {
                "name": hospital.name,
                "address": hospital.address,
            },

            "slot": {
                "date": slot.date,
                "start_time": slot.start_time,
                "end_time": slot.end_time,
            },
        }

        return Response(data)
