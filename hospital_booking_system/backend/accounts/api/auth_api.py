import random

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import PatientOTP, PatientProfile, UserProfile
from django.utils import timezone
from django.contrib.auth import authenticate


OTP_LIMIT = 3
OTP_WINDOW_MINUTES = 10

class DoctorLoginAPIView(APIView):
    permission_classes = []

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response(
                {"error": "username and password are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(username=username, password=password)
        if not user:
            return Response(
                {"error": "Invalid credentials"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # HARD ROLE CHECK
        try:
            profile = user.profile
        except UserProfile.DoesNotExist:
            return Response(
                {"error": "User profile missing"},
                status=status.HTTP_403_FORBIDDEN
            )

        if profile.role != "DOCTOR":
            return Response(
                {"error": "Only doctors can login here"},
                status=status.HTTP_403_FORBIDDEN
            )

        refresh = RefreshToken.for_user(user)

        return Response({
            "refresh": str(refresh),
            "access": str(refresh.access_token)
        })




class RequestOTPAPIView(APIView):
    """
    POST API to request OTP for patient login
    """

    permission_classes = []  # Public endpoint

    def post(self, request):
        phone = request.data.get('phone')

        if not phone:
            return Response(
                {"error": "phone is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        window_start = timezone.now() - timezone.timedelta(minutes=OTP_WINDOW_MINUTES)

        recent_otp_count = PatientOTP.objects.filter(
            phone=phone,
            created_at__gte=window_start
        ).count()

        if recent_otp_count >= OTP_LIMIT:
            return Response(
                {
                    "error": "Too many OTP requests. Please try again later."
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )
        # Invalidate old unused OTPs
        PatientOTP.objects.filter(
            phone=phone,
            is_used=False
        ).update(is_used=True)

        # Generate 6-digit OTP
        otp = str(random.randint(100000, 999999))

        # Store OTP
        PatientOTP.objects.create(
            phone=phone,
            otp=otp
        )

        # TEMP: Log OTP (replace with SMS gateway later)
        print(f"[OTP] Phone: {phone}, OTP: {otp}")

        return Response(
            {"message": "OTP sent successfully"},
            status=status.HTTP_200_OK
        )


#################
        
#################

class VerifyOTPAPIView(APIView):
    """
    POST API to verify OTP and issue JWT for patient
    """

    permission_classes = []  # Public endpoint

    def post(self, request):
        phone = request.data.get('phone')
        otp = request.data.get('otp')

        if not phone or not otp:
            return Response(
                {"error": "phone and otp are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            otp_obj = PatientOTP.objects.filter(
                phone=phone,
                otp=otp,
                is_used=False
            ).latest('created_at')
        except PatientOTP.DoesNotExist:
            return Response(
                {"error": "Invalid OTP"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if otp_obj.is_expired():
            return Response(
                {"error": "OTP expired"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Mark OTP as used
        otp_obj.is_used = True
        otp_obj.save()

        # Get or create User
        user, created = User.objects.get_or_create(
            username=phone
        )

        # Ensure patient role/profile exists
        UserProfile.objects.get_or_create(
            user=user,
            defaults={'role': 'PATIENT'}
        )

        patient_profile, created = PatientProfile.objects.get_or_create(
            phone=phone,
            defaults={'user': user}
        )
        if not created and patient_profile.user != user:
            patient_profile.user = user
            patient_profile.save()

        # Issue JWT tokens
        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
                "role": "PATIENT",
                "phone": phone
            },
            status=status.HTTP_200_OK
        )
