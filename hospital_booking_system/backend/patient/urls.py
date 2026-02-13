from django.urls import path

from hospital.api.patient_api import HospitalListAPIView
from department.api.patient_api import DepartmentListByHospitalAPIView
from doctor.api.patient_api import DoctorListByDepartmentAPIView
from doctor.api.patient_slot_api import PatientDoctorSlotListAPIView
from doctor.api.patient_slot_api import PatientDoctorSlotListAPIView
from doctor.api.patient_booking_preview_api import PatientBookingPreviewAPIView
from doctor.api.patient_booking_confirm_api import PatientBookingConfirmAPIView
from doctor.api.patient_my_appointments_api import PatientMyAppointmentsAPIView
from doctor.api.patient_cancel_appointment_api import PatientCancelAppointmentAPIView
from doctor.api.patient_reschedule_appointment_api import PatientRescheduleAppointmentAPIView
from doctor.api.patient_appointments_api import PatientAppointmentListAPIView
from doctor.api.patient_appointment_detail_api import PatientAppointmentDetailAPIView
from doctor.api.patient_reschedule_preview_api import PatientReschedulePreviewAPIView
from doctor.api.patient_reschedule_confirm_api import PatientRescheduleConfirmAPIView



urlpatterns = [
    # Patient navigation APIs
    path(
        "hospitals/",
        HospitalListAPIView.as_view(),
        name="patient-hospital-list"
    ),
    path(
        "hospitals/<int:hospital_id>/departments/",
        DepartmentListByHospitalAPIView.as_view(),
        name="patient-department-list"
    ),
    path(
        "departments/<int:department_id>/doctors/",
        DoctorListByDepartmentAPIView.as_view(),
        name="patient-doctor-list"
    ),
    path(
        "doctors/<int:doctor_id>/slots/",
        PatientDoctorSlotListAPIView.as_view(),
        name="patient-doctor-slot-list"
    ),
    path(
    "bookings/preview/",
    PatientBookingPreviewAPIView.as_view(),
    name="patient-booking-preview"
    ),
    path(
    "bookings/confirm/",
    PatientBookingConfirmAPIView.as_view(),
    name="patient-booking-confirm"
    ),
    path(
    "appointments/",
    PatientMyAppointmentsAPIView.as_view(),
    name="patient-my-appointments"
    ),
    path(
    "appointments/<int:appointment_id>/cancel/",
    PatientCancelAppointmentAPIView.as_view(),
    name="patient-cancel-appointment"
    ),
    path(
    "appointments/<int:appointment_id>/reschedule/",
    PatientRescheduleAppointmentAPIView.as_view(),
    name="patient-reschedule-appointment"
    ),
    path(
    "appointments/",
    PatientAppointmentListAPIView.as_view()
    ,name="patient-appointment-list"
    ),
    path(
        "appointments/<int:appointment_id>/",
        PatientAppointmentDetailAPIView.as_view()
        ,name="patient-appointment-detail"
    ),
    path(
        "appointments/<int:appointment_id>/reschedule/preview/",
        PatientReschedulePreviewAPIView.as_view(),
        name="patient-reschedule-preview"
    ),
    path(
        "appointments/reschedule/confirm/",
        PatientRescheduleConfirmAPIView.as_view(),
        name="patient-reschedule-confirm"
    ),


]
