from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone

from doctor.models import Appointment
from accounts.permissions import IsDoctorUser


class DoctorMarkArrivedAPIView(APIView):
    """
    Doctor marks patient as arrived
    """

    permission_classes = [IsDoctorUser]

    def post(self, request, appointment_id):

        try:
            appointment = Appointment.objects.select_related(
                "appointment_slot__doctor"
            ).get(id=appointment_id)
        except Appointment.DoesNotExist:
            return Response(
                {"error": "Appointment not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Ensure doctor owns appointment
        if appointment.appointment_slot.doctor.user != request.user:
            return Response(
                {"error": "Not your appointment"},
                status=status.HTTP_403_FORBIDDEN
            )

        # Only BOOKED appointments can arrive
        if appointment.status != "BOOKED":
            return Response(
                {"error": f"Cannot mark arrived. Current status: {appointment.status}"},
                status=status.HTTP_400_BAD_REQUEST
            )

        appointment.status = "ARRIVED"
        appointment.arrived_at = timezone.now()
        appointment.save(update_fields=["status", "arrived_at"])

        return Response(
            {"message": "Patient marked as arrived"},
            status=status.HTTP_200_OK
        )
