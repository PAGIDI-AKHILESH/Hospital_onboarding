from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from doctor.models import Appointment


class PatientAppointmentListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_phone = request.user.username

        appointments = Appointment.objects.filter(
            patient_phone=user_phone
        ).select_related(
            "appointment_slot__doctor__department__hospital"
        ).order_by("-appointment_slot__date")

        data = []

        for appt in appointments:
            slot = appt.appointment_slot
            doctor = slot.doctor
            hospital = doctor.department.hospital

            data.append({
                "appointment_id": appt.id,
                "doctor": str(doctor),
                "hospital": hospital.name,
                "date": slot.date,
                "start_time": slot.start_time,
                "end_time": slot.end_time,
                "status": appt.status
            })

        return Response(data)
