from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone

from accounts.models import PatientProfile
from doctor.models import Appointment


class PatientMyAppointmentsAPIView(APIView):
    """
    Patient API: List my appointments
    """

    def get(self, request):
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

        patient_phone = patient_profile.phone
        today = timezone.localdate()

        # Fetch appointments for this patient
        appointments = (
            Appointment.objects
            .filter(patient_phone=patient_phone)
            .select_related(
                "appointment_slot",
                "appointment_slot__doctor",
                "appointment_slot__doctor__department",
                "appointment_slot__doctor__department__hospital",
            )
            .order_by(
                "appointment_slot__date",
                "appointment_slot__start_time"
            )
        )

        data = []

        for appt in appointments:
            slot = appt.appointment_slot
            doctor = slot.doctor
            department = doctor.department
            hospital = department.hospital

            data.append({
                "appointment_id": appt.id,
                "doctor": f"Dr. {doctor.first_name} {doctor.last_name}",
                "department": department.name,
                "hospital": hospital.name,
                "date": slot.date,
                "start_time": slot.start_time,
                "end_time": slot.end_time,
                "status": appt.status,
            })

        return Response(data, status=status.HTTP_200_OK)
