from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from doctor.models import Appointment


class DoctorAppointmentDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, appointment_id):
        user = request.user
        doctor = user.doctor_profile.doctor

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
        if appointment.appointment_slot.doctor != doctor:
            return Response(
                {"error": "Unauthorized"},
                status=status.HTTP_403_FORBIDDEN
            )

        slot = appointment.appointment_slot

        data = {
            "appointment_id": appointment.id,
            "date": slot.date,
            "start_time": slot.start_time,
            "end_time": slot.end_time,
            "status": appointment.status,

            "patient": {
                "name": appointment.patient_name,
                "phone": appointment.patient_phone,
                "email": appointment.patient_email,
            }
        }

        return Response(data, status=status.HTTP_200_OK)
