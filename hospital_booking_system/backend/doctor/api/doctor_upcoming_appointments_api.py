from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from django.utils import timezone

from doctor.models import Appointment


class DoctorUpcomingAppointmentsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        doctor = user.doctor_profile.doctor

        today = timezone.localdate()

        appointments = (
            Appointment.objects
            .select_related("appointment_slot")
            .filter(
                appointment_slot__doctor=doctor,
                appointment_slot__date__gt=today,
                status="BOOKED"
            )
            .order_by(
                "appointment_slot__date",
                "appointment_slot__start_time"
            )
        )

        data = []

        for appt in appointments:
            slot = appt.appointment_slot
            data.append({
                "appointment_id": appt.id,
                "date": slot.date,
                "start_time": slot.start_time,
                "end_time": slot.end_time,
                "patient_name": appt.patient_name,
                "patient_phone": appt.patient_phone,
                "patient_email": appt.patient_email,
            })

        return Response(
            {
                "from_date": today + timezone.timedelta(days=1),
                "total_appointments": len(data),
                "appointments": data
            },
            status=status.HTTP_200_OK
        )
