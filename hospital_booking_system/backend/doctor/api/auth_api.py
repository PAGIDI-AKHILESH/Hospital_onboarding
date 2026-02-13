from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from accounts.models import UserProfile


class DoctorTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom JWT serializer to allow only DOCTOR users
    """

    def validate(self, attrs):
        data = super().validate(attrs)

        user = self.user

        try:
            profile = user.profile
        except UserProfile.DoesNotExist:
            raise ValueError("User profile not found")

        if profile.role != 'DOCTOR':
            raise ValueError("User is not a doctor")

        # Add extra info to token response
        data['role'] = profile.role
        data['username'] = user.username

        return data


class DoctorLoginAPIView(TokenObtainPairView):
    serializer_class = DoctorTokenObtainPairSerializer
