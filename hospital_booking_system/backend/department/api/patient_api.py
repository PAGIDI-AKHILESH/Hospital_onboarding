from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from department.models import Department


class DepartmentListByHospitalAPIView(APIView):
    """
    Public API: List departments for a given hospital
    """

    permission_classes = []  # Public endpoint

    def get(self, request, hospital_id):
        departments = Department.objects.filter(
            hospital_id=hospital_id
        ).order_by("name")

        data = []

        for dept in departments:
            data.append({
                "id": dept.id,
                "name": dept.name,
                "short_description": dept.short_description,
                "overview": dept.overview,
                "appointment_duration_minutes": dept.appointment_duration_minutes,
                "consultation_fee": dept.consultation_fee,
                "icon": (
                    dept.icon_image.url
                    if dept.icon_image
                    else None
                ),
                "banner": (
                    dept.banner_image.url
                    if dept.banner_image
                    else None
                ),
            })

        return Response(data, status=status.HTTP_200_OK)
