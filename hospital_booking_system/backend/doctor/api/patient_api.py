from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from doctor.models import Doctor


class DoctorListByDepartmentAPIView(APIView):
    """
    Public API: List doctors for a given department
    """

    permission_classes = []  # Public endpoint

    def get(self, request, department_id):
        doctors = Doctor.objects.filter(
            department_id=department_id
        ).order_by("first_name", "last_name")

        data = []

        for doctor in doctors:
            data.append({
                "id": doctor.id,
                "full_name": f"Dr. {doctor.first_name} {doctor.last_name}",
                "specialty": doctor.specialty,
                "experience_years": doctor.years_of_experience,
                "languages": doctor.languages_spoken,
                "profile_photo": (
                    doctor.profile_photo.url
                    if doctor.profile_photo
                    else None
                ),
            })

        return Response(data, status=status.HTTP_200_OK)
