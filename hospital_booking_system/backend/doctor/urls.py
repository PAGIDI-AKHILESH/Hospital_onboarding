from django.urls import path, include
from django.contrib import admin
from doctor.api.booking_api import (
    BookAppointmentAPIView,
    AvailableAppointmentSlotsAPIView,
    MyAppointmentsAPIView,
    CancelAppointmentAPIView,
    RescheduleAppointmentAPIView,
)
from doctor.api.dashboard_api import (
    DoctorTodayAppointmentsAPIView,
    DoctorUpcomingAppointmentsAPIView,
    DoctorSlotUtilizationAPIView,
) 
from doctor.api.auth_api import DoctorLoginAPIView
from doctor.api.patient_api import DoctorListByDepartmentAPIView
from doctor.api.doctor_today_appointments_api import DoctorTodayAppointmentsAPIView
from doctor.api.doctor_upcoming_appointments_api import DoctorUpcomingAppointmentsAPIView
from doctor.api.doctor_appointment_detail_api import DoctorAppointmentDetailAPIView
from doctor.api.doctor_mark_arrived_api import DoctorMarkArrivedAPIView

urlpatterns = [
    path(
        'book-appointment/',
        BookAppointmentAPIView.as_view(),
        name='book-appointment'
    ),
    path(
        'available-slots/',
        AvailableAppointmentSlotsAPIView.as_view(),
        name='available-slots'
    ),
    path(
        'my-appointments/',
        MyAppointmentsAPIView.as_view(),
        name='my-appointments'
    ),
    path(
        'cancel-appointment/',
        CancelAppointmentAPIView.as_view(),
        name='cancel-appointment'
    ),
    path(
        'reschedule-appointment/', 
        RescheduleAppointmentAPIView.as_view(), 
        name='reschedule-appointment'
    ),
    path(
    'dashboard/today-appointments/',
    DoctorTodayAppointmentsAPIView.as_view(),
    name='doctor-today-appointments'
    ),
    path(
    'dashboard/upcoming-appointments/',
    DoctorUpcomingAppointmentsAPIView.as_view(),
    name='doctor-upcoming-appointments'
    ),
    path(
    'dashboard/slot-utilization/',
    DoctorSlotUtilizationAPIView.as_view(),
    name='doctor-slot-utilization'
    ),
    path(
    'auth/doctor/login/',
    DoctorLoginAPIView.as_view(),
    name='doctor-login'
    ),
    path(
    "patient/departments/<int:department_id>/doctors/",
    DoctorListByDepartmentAPIView.as_view(),
    name="patient-doctor-list"
    ),
    path(
        "appointments/today/",
        DoctorTodayAppointmentsAPIView.as_view(),
        name="doctor-today-appointments"
    ),
    path(
        "appointments/upcoming/",
        DoctorUpcomingAppointmentsAPIView.as_view(),
        name="doctor-upcoming-appointments"
    ),
    path(
        "appointments/<int:appointment_id>/",
        DoctorAppointmentDetailAPIView.as_view(),
        name="doctor-appointment-detail"
    ),
    path(
    "appointments/<int:appointment_id>/arrive/",
    DoctorMarkArrivedAPIView.as_view(),
    name="doctor-mark-arrived",
    ),

]


