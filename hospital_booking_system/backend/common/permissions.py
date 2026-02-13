from rest_framework.permissions import BasePermission


class IsPatient(BasePermission):
    """
    Allows access only to users with patient profile
    """

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and hasattr(request.user, "patient_profile")
        )
