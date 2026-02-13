from django.contrib import admin
from .models import UserProfile, PatientProfile, DoctorProfile, PatientOTP

admin.site.register(UserProfile)
admin.site.register(PatientProfile)
admin.site.register(DoctorProfile)
admin.site.register(PatientOTP)
