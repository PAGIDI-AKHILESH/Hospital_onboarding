from datetime import date

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from doctor.models import Appointment, AppointmentSlot
from django.utils import timezone
from django.db.models import Sum

from rest_framework.permissions import IsAuthenticated
from accounts.models import UserProfile


class DoctorTodayAppointmentsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        # Ensure user is a doctor
        if not hasattr(user, 'profile') or user.profile.role != 'DOCTOR':
            return Response(
                {"error": "Only doctors can access this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )

        doctor = user.doctor_profile.doctor
        today = timezone.localdate()

        appointments = Appointment.objects.filter(
            appointment_slot__doctor=doctor,
            appointment_slot__date=today,
            status='BOOKED'
        ).select_related(
            'appointment_slot'
        ).order_by('appointment_slot__start_time')

        data = []

        for appointment in appointments:
            slot = appointment.appointment_slot
            data.append({
                "appointment_id": appointment.id,
                "patient_name": appointment.patient_name,
                "patient_phone": appointment.patient_phone,
                "start_time": slot.start_time,
                "end_time": slot.end_time,
                "consultation_fee": slot.consultation_fee,
            })

        return Response(data, status=status.HTTP_200_OK)

class DoctorUpcomingAppointmentsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        if not hasattr(user, 'profile') or user.profile.role != 'DOCTOR':
            return Response(
                {"error": "Only doctors can access this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )

        doctor = user.doctor_profile.doctor
        today = timezone.localdate()

        appointments = Appointment.objects.filter(
            appointment_slot__doctor=doctor,
            appointment_slot__date__gte=today,
            status='BOOKED'
        ).select_related(
            'appointment_slot'
        ).order_by(
            'appointment_slot__date',
            'appointment_slot__start_time'
        )

        data = []

        for appointment in appointments:
            slot = appointment.appointment_slot
            data.append({
                "appointment_id": appointment.id,
                "patient_name": appointment.patient_name,
                "patient_phone": appointment.patient_phone,
                "date": slot.date,
                "start_time": slot.start_time,
                "end_time": slot.end_time,
                "consultation_fee": slot.consultation_fee,
            })

        return Response(data, status=status.HTTP_200_OK)

    
class DoctorSlotUtilizationAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        if not hasattr(user, 'profile') or user.profile.role != 'DOCTOR':
            return Response(
                {"error": "Only doctors can access this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )

        doctor = user.doctor_profile.doctor
        date_param = request.query_params.get('date')

        if date_param:
            try:
                target_date = timezone.datetime.fromisoformat(date_param).date()
            except ValueError:
                return Response(
                    {"error": "Invalid date format. Use YYYY-MM-DD"},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            target_date = timezone.localdate()

        slots = AppointmentSlot.objects.filter(
            doctor=doctor,
            date=target_date,
            is_active=True
        )

        total_slots = slots.count()
        booked_slots = slots.filter(current_bookings__gt=0).count()
        available_slots = total_slots - booked_slots

        utilization_percent = (
            round((booked_slots / total_slots) * 100, 2)
            if total_slots > 0 else 0
        )

        return Response(
            {
                "doctor": str(doctor),
                "date": target_date,
                "total_slots": total_slots,
                "booked_slots": booked_slots,
                "available_slots": available_slots,
                "utilization_percent": utilization_percent,
            },
            status=status.HTTP_200_OK
        )
