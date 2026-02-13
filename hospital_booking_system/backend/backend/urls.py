from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path("api/doctor/", include("doctor.urls")),
    path('api/accounts/', include('accounts.urls')),
    path("api/", include("hospital.urls")),
    path("api/", include("department.urls")),
    path("api/patient/", include("patient.urls")),

]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

