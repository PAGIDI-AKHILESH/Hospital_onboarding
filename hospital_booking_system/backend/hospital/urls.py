from django.urls import path, include
from hospital.api.patient_api import HospitalListAPIView

urlpatterns = [
    path(
        "patient/hospitals/",
        HospitalListAPIView.as_view(),
        name="patient-hospital-list"
    ),
]
