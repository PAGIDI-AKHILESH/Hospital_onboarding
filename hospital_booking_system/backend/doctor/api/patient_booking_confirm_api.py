from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
from django.utils import timezone

from doctor.models import AppointmentSlot, Appointment
from common.notifications.service import notify
from common.notifications.events import APPOINTMENT_BOOKED
from common.audit.service import log_action
from common.permissions import IsPatient
from doctor.serializers.patient_booking_serializers import BookingConfirmSerializer



class PatientBookingConfirmAPIView(APIView):
    """
    Patient Booking Confirm API
    - Creates appointment
    - Final step after preview
    """
    permission_classes = [IsPatient]
    def post(self, request):
        serializer = BookingConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        slot_id = request.data.get("slot_id")
        booking_for = request.data.get("booking_for")
        confirmed_details = request.data.get("confirmed_patient_details")

        if not slot_id or not booking_for or not confirmed_details:
            return Response(
                {"error": "slot_id, booking_for and confirmed_patient_details are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate slot
        try:
            slot = AppointmentSlot.objects.select_for_update().get(
                id=slot_id,
                is_active=True,
                date__gte=timezone.localdate()
            )
        except AppointmentSlot.DoesNotExist:
            return Response(
                {"error": "Invalid or inactive slot"},
                status=status.HTTP_404_NOT_FOUND
            )

        with transaction.atomic():
            # Re-check availability
            if slot.current_bookings >= slot.max_bookings:
                return Response(
                    {"error": "Slot is already full"},
                    status=status.HTTP_409_CONFLICT
                )

            # Create appointment
            appointment = Appointment.objects.create(
                appointment_slot=slot,
                patient_name=confirmed_details.get("name"),
                patient_phone=confirmed_details.get("phone"),
                patient_email=confirmed_details.get("email"),
                status="BOOKED"
            )

            # Update slot booking count
            slot.current_bookings += 1
            slot.save(update_fields=["current_bookings"])

        # ✅ NOTIFICATION — AFTER successful transaction
        notify(
            event_type=APPOINTMENT_BOOKED,
            payload={
                "appointment_id": appointment.id,
                "doctor": str(slot.doctor),
                "date": str(slot.date),
                "start_time": str(slot.start_time),
                "patient_name": appointment.patient_name,
                "patient_phone": appointment.patient_phone,
            }
        )
        log_action(
            actor=request.user if request.user.is_authenticated else None,
            action="BOOK_APPOINTMENT",
            entity_type="Appointment",
            entity_id=appointment.id,
            metadata={
                "slot_id": slot.id,
                "doctor": str(slot.doctor),
                "date": str(slot.date),
            }
        )


        return Response(
            {
                "message": "Appointment booked successfully",
                "appointment_id": appointment.id,
                "slot_id": slot.id
            },
            status=status.HTTP_201_CREATED
        )
