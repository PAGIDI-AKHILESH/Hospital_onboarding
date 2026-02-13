from django.urls import path
from accounts.api.auth_api import RequestOTPAPIView, VerifyOTPAPIView, DoctorLoginAPIView

urlpatterns = [
    path(
        'auth/patient/request-otp/',
        RequestOTPAPIView.as_view(),
        name='patient-request-otp'
    ),
    path(
        'auth/patient/verify-otp/',
        VerifyOTPAPIView.as_view(),
        name='patient-verify-otp'
    ),
    path(
        "auth/doctor/login/",
        DoctorLoginAPIView.as_view(),
        name="doctor-login"
    ),
    
]
