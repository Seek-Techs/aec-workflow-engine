from django.urls import path
from apps.health.views import health
from apps.evidence.views import evidence_detail, evidence_download, evidence_register

urlpatterns = [
    path("health/", health, name="health"),
    path("api/evidence/", evidence_register, name="evidence-register"),
    path("api/evidence/<uuid:evidence_id>/", evidence_detail, name="evidence-detail"),
    path("api/evidence/<uuid:evidence_id>/download/", evidence_download, name="evidence-download"),
]
