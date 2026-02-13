from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone

from doctor.models import AppointmentSlot
from accounts.models import PatientProfile
from doctor.serializers.patient_booking_serializers import BookingPreviewSerializer


class PatientBookingPreviewAPIView(APIView):
    """
    Patient Booking Preview API
    - Does NOT create appointment
    - Prepares data for confirmation
    """

    def post(self, request):
        serializer = BookingPreviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        slot_id = serializer.validated_data["slot_id"]
        booking_for = serializer.validated_data["booking_for"]

        if not slot_id or not booking_for:
            return Response(
                {"error": "slot_id and booking_for are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate slot
        try:
            slot = AppointmentSlot.objects.get(
                id=slot_id,
                is_active=True,
                date__gte=timezone.localdate()
            )
        except AppointmentSlot.DoesNotExist:
            return Response(
                {"error": "Invalid or inactive slot"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Check availability
        if slot.current_bookings >= slot.max_bookings:
            return Response(
                {"error": "Slot is already full"},
                status=status.HTTP_409_CONFLICT
            )

        # CASE 1: Booking for self
        if booking_for == "SELF":
            if not request.user.is_authenticated:
                return Response(
                    {"error": "Authentication required"},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            try:
                patient_profile = PatientProfile.objects.get(user=request.user)
            except PatientProfile.DoesNotExist:
                return Response(
                    {"error": "Patient profile not found"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            user = request.user
            preview_data = {
                "name": (
                    f"{user.first_name} {user.last_name}".strip()
                    if user.first_name or user.last_name
                    else user.username
                ),
                "phone": patient_profile.phone,
                "email": user.email if user.email else None,
            }

        # CASE 2: Booking for other
        elif booking_for == "OTHER":
            patient_details = request.data.get("patient_details")

            if not patient_details:
                return Response(
                    {"error": "patient_details are required for OTHER booking"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            preview_data = patient_details

        else:
            return Response(
                {"error": "Invalid booking_for value"},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            {
                "slot_id": slot.id,
                "doctor_id": slot.doctor.id,
                "date": slot.date,
                "start_time": slot.start_time,
                "end_time": slot.end_time,
                "consultation_fee": slot.consultation_fee,
                "booking_for": booking_for,
                "preview_patient_details": preview_data,
                "confirmation_required": True
            },
            status=status.HTTP_200_OK
        )
