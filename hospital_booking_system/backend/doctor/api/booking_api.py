from django.db import models
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from django.core.exceptions import ValidationError

from doctor.models import AppointmentSlot
from doctor.services.booking_service import (
    book_appointment,
    cancel_appointment,
    reschedule_appointment,
)
from doctor.models import Appointment


class BookAppointmentAPIView(APIView):
    """
    POST API to book an appointment slot
    """

    def post(self, request):
        try:
            slot_id = request.data.get('slot_id')
            patient_name = request.data.get('patient_name')
            patient_phone = request.data.get('patient_phone')
            patient_email = request.data.get('patient_email', None)

            if not all([slot_id, patient_name, patient_phone]):
                return Response(
                    {"error": "slot_id, patient_name, patient_phone are required"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            try:
                slot = AppointmentSlot.objects.get(id=slot_id, is_active=True)
            except AppointmentSlot.DoesNotExist:
                return Response(
                    {"error": "Invalid or inactive appointment slot"},
                    status=status.HTTP_404_NOT_FOUND
                )

            appointment = book_appointment(
                appointment_slot=slot,
                patient_name=patient_name,
                patient_phone=patient_phone,
                patient_email=patient_email
            )

            return Response(
                {
                    "message": "Appointment booked successfully",
                    "appointment_id": appointment.id,
                    "slot": {
                        "date": slot.date,
                        "start_time": slot.start_time,
                        "end_time": slot.end_time,
                        "doctor": str(slot.doctor),
                    }
                },
                status=status.HTTP_201_CREATED
            )

        except ValidationError as e:
            return Response(
                {"error": e.message},
                status=status.HTTP_400_BAD_REQUEST
            )



class AvailableAppointmentSlotsAPIView(APIView):
    """
    GET API to list available appointment slots
    """

    def get(self, request):
        slots = AppointmentSlot.objects.filter(
            is_active=True,
            current_bookings__lt=models.F('max_bookings')
        ).select_related('doctor').order_by('date', 'start_time')

        data = []

        for slot in slots:
            data.append({
                "slot_id": slot.id,
                "doctor": str(slot.doctor),
                "date": slot.date,
                "start_time": slot.start_time,
                "end_time": slot.end_time,
                "consultation_fee": slot.consultation_fee,
            })

        return Response(data, status=status.HTTP_200_OK)

class MyAppointmentsAPIView(APIView):
    """
    GET API to list a patient's appointments using phone number
    """

    def get(self, request):
        patient_phone = request.query_params.get('patient_phone')

        if not patient_phone:
            return Response(
                {"error": "patient_phone query parameter is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        appointments = Appointment.objects.filter(
            patient_phone=patient_phone
        ).select_related(
            'appointment_slot',
            'appointment_slot__doctor'
        ).order_by('-booked_at')

        data = []

        for appointment in appointments:
            slot = appointment.appointment_slot
            data.append({
                "appointment_id": appointment.id,
                "doctor": str(slot.doctor),
                "date": slot.date,
                "start_time": slot.start_time,
                "end_time": slot.end_time,
                "status": appointment.status,
                "consultation_fee": slot.consultation_fee,
                "booked_at": appointment.booked_at,
            })

        return Response(data, status=status.HTTP_200_OK)
    
class CancelAppointmentAPIView(APIView):
    """
    POST API to cancel an appointment
    """

    def post(self, request):
        appointment_id = request.data.get('appointment_id')

        if not appointment_id:
            return Response(
                {"error": "appointment_id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            appointment = cancel_appointment(int(appointment_id))

            return Response(
                {
                    "message": "Appointment cancelled successfully",
                    "appointment_id": appointment.id,
                    "status": appointment.status,
                },
                status=status.HTTP_200_OK
            )

        except ValidationError as e:
            return Response(
                {"error": e.message},
                status=status.HTTP_400_BAD_REQUEST
            )

class RescheduleAppointmentAPIView(APIView):
    """
    POST API to reschedule an appointment
    """

    def post(self, request):
        appointment_id = request.data.get('appointment_id')
        new_slot_id = request.data.get('new_slot_id')

        if not appointment_id or not new_slot_id:
            return Response(
                {"error": "appointment_id and new_slot_id are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            appointment = reschedule_appointment(
                appointment_id=int(appointment_id),
                new_slot_id=int(new_slot_id)
            )

            return Response(
                {
                    "message": "Appointment rescheduled successfully",
                    "appointment_id": appointment.id,
                    "new_slot": {
                        "slot_id": appointment.appointment_slot.id,
                        "date": appointment.appointment_slot.date,
                        "start_time": appointment.appointment_slot.start_time,
                        "end_time": appointment.appointment_slot.end_time,
                        "doctor": str(appointment.appointment_slot.doctor),
                    }
                },
                status=status.HTTP_200_OK
            )

        except ValidationError as e:
            return Response(
                {"error": e.message},
                status=status.HTTP_400_BAD_REQUEST
            )