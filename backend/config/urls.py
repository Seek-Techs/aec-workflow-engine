from django.urls import path
from apps.health.views import health
from apps.decisions.views import decision_create, decision_detail, decision_reconstruction_export
from apps.evidence.views import (
    evidence_detail, evidence_download, evidence_register,
    evidence_link_create, evidence_link_list, evidence_link_withdraw,
    evidence_replace, evidence_history,
)

urlpatterns = [
    path("health/", health, name="health"),
    path("api/evidence/", evidence_register, name="evidence-register"),
    path("api/evidence/<uuid:evidence_id>/", evidence_detail, name="evidence-detail"),
    path("api/evidence/<uuid:evidence_id>/download/", evidence_download, name="evidence-download"),
    path("api/evidence/<uuid:evidence_id>/links/", evidence_link_list, name="evidence-link-list"),
    path("api/evidence/<uuid:evidence_id>/links/create/", evidence_link_create, name="evidence-link-create"),
    path("api/evidence-links/<uuid:evidence_link_id>/withdraw/", evidence_link_withdraw, name="evidence-link-withdraw"),
    path("api/evidence/<uuid:evidence_id>/replace/", evidence_replace, name="evidence-replace"),
    path("api/evidence/<uuid:evidence_id>/history/", evidence_history, name="evidence-history"),
    path("api/decisions/", decision_create, name="decision-create"),
    path("api/decisions/<uuid:decision_id>/", decision_detail, name="decision-detail"),\n    path("api/decisions/<uuid:decision_id>/reconstruction/", decision_reconstruction_export, name="decision-reconstruction-export"),
]
