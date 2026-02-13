from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from django.db import transaction
from django.utils import timezone

from doctor.models import Appointment, AppointmentSlot


class PatientRescheduleConfirmAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        appointment_id = request.data.get("appointment_id")
        new_slot_id = request.data.get("new_slot_id")

        if not appointment_id or not new_slot_id:
            return Response(
                {"error": "appointment_id and new_slot_id are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            appointment = Appointment.objects.select_for_update().get(
                id=appointment_id
            )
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

        old_slot = appointment.appointment_slot

        # Validate new slot
        try:
            new_slot = AppointmentSlot.objects.select_for_update().get(
                id=new_slot_id,
                is_active=True,
                date__gte=timezone.localdate()
            )
        except AppointmentSlot.DoesNotExist:
            return Response(
                {"error": "Invalid or inactive new slot"},
                status=status.HTTP_404_NOT_FOUND
            )

        if new_slot.current_bookings >= new_slot.max_bookings:
            return Response(
                {"error": "New slot is full"},
                status=status.HTTP_409_CONFLICT
            )

        with transaction.atomic():
            # Cancel old appointment
            appointment.status = "CANCELLED"
            appointment.save(update_fields=["status"])

            old_slot.current_bookings -= 1
            old_slot.save(update_fields=["current_bookings"])

            # Create new appointment
            new_appointment = Appointment.objects.create(
                appointment_slot=new_slot,
                patient_name=appointment.patient_name,
                patient_phone=appointment.patient_phone,
                patient_email=appointment.patient_email,
                status="BOOKED"
            )

            new_slot.current_bookings += 1
            new_slot.save(update_fields=["current_bookings"])

        return Response(
            {
                "message": "Appointment rescheduled successfully",
                "old_appointment_id": appointment.id,
                "new_appointment_id": new_appointment.id
            },
            status=status.HTTP_200_OK
        )
