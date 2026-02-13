from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from django.utils import timezone

from doctor.models import AppointmentSlot
from doctor.models import Doctor


class PatientDoctorSlotListAPIView(APIView):
    """
    Public API: List available slots for a doctor (patient context)
    """

    permission_classes = []  # Public read-only endpoint

    def get(self, request, doctor_id):
        try:
            doctor = Doctor.objects.get(id=doctor_id)
        except Doctor.DoesNotExist:
            return Response(
                {"error": "Doctor not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        today = timezone.localdate()

        slots = AppointmentSlot.objects.filter(
            doctor=doctor,
            date__gte=today,
            is_active=True
        ).order_by("date", "start_time")

        data = []

        for slot in slots:
            available = slot.current_bookings < slot.max_bookings

            data.append({
                "slot_id": slot.id,
                "date": slot.date,
                "start_time": slot.start_time,
                "end_time": slot.end_time,
                "consultation_fee": slot.consultation_fee,
                "available": available
            })

        return Response(data, status=status.HTTP_200_OK)
