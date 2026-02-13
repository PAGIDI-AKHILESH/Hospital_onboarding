from rest_framework.permissions import BasePermission


class IsDoctorUser(BasePermission):
    """
    Allows access only to users linked to a DoctorProfile
    """

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        return hasattr(user, "doctorprofile")


class IsPatientUser(BasePermission):
    """
    Allows access only to users linked to a PatientProfile
    """

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        return hasattr(user, "patientprofile")
