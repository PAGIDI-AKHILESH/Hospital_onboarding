from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from hospital.models import Hospital


class HospitalListAPIView(APIView):
    """
    Public API: List all hospitals for patient discovery
    """

    permission_classes = []  # Public endpoint

    def get(self, request):
        hospitals = Hospital.objects.all().order_by("name")

        data = []

        for hospital in hospitals:
            data.append({
                "id": hospital.id,
                "name": hospital.name,
                "address": hospital.address,
                "description": hospital.description,
                "phone": hospital.phone,
                "website": hospital.website,
                "image": (
                    hospital.image.url
                    if hospital.image
                    else None
                ),
            })

        return Response(data, status=status.HTTP_200_OK)
