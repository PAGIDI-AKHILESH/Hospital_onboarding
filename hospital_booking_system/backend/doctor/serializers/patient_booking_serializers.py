from rest_framework import serializers


class BookingPreviewSerializer(serializers.Serializer):
    BOOKING_FOR_CHOICES = ["SELF", "OTHER"]

    slot_id = serializers.IntegerField(required=True)
    booking_for = serializers.ChoiceField(choices=BOOKING_FOR_CHOICES)

class ConfirmedPatientDetailsSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    phone = serializers.CharField(max_length=15)
    email = serializers.EmailField(required=False, allow_blank=True)


class BookingConfirmSerializer(serializers.Serializer):
    BOOKING_FOR_CHOICES = ["SELF", "OTHER"]

    slot_id = serializers.IntegerField(required=True)
    booking_for = serializers.ChoiceField(choices=BOOKING_FOR_CHOICES)
    confirmed_patient_details = ConfirmedPatientDetailsSerializer()