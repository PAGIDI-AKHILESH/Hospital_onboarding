from django.urls import path
from department.api.patient_api import DepartmentListByHospitalAPIView

urlpatterns = [
    path(
        "patient/hospitals/<int:hospital_id>/departments/",
        DepartmentListByHospitalAPIView.as_view(),
        name="patient-department-list"
    ),
]
