"""Authenticated decision recording and frozen-basis retrieval endpoints."""
import json
from functools import wraps

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_datetime
from django.utils.timezone import is_naive, make_aware
from django.views.decorators.http import require_GET, require_POST

from .models import DecisionBasisItem, ReviewDecision
from .services import (\n    DecisionRecordingError, record_decision_with_basis, verify_snapshot_hash,\n    build_decision_reconstruction_package,\n)


def _authenticated(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"detail": "Authentication required."}, status=401)
        return view(request, *args, **kwargs)
    return wrapped


def _decision_visible_or_404(request, decision_id):
    decision = get_object_or_404(ReviewDecision.objects.select_related("basis_snapshot"), pk=decision_id)
    if decision.decided_by_id != request.user.pk and not (request.user.is_staff or request.user.is_superuser):
        from django.http import Http404
        raise Http404
    return decision


def _serialise_decision(decision):
    return {
        "decision_id": str(decision.decision_id),
        "project_id": str(decision.project_id),
        "target_type": decision.target_type,
        "target_record_id": str(decision.target_record_id),
        "target_revision_id": str(decision.target_revision_id),
        "decision_kind": decision.decision_kind,
        "outcome": decision.outcome,
        "conditions": decision.conditions,
        "comments": decision.comments,
        "decided_by_id": decision.decided_by_id,
        "occurred_at": decision.occurred_at.isoformat(),
        "recorded_at": decision.recorded_at.isoformat(),
        "authority_verification_status": decision.authority_verification_status,
    }


def _serialise_basis(snapshot):
    items = []
    for item in snapshot.items.all():
        items.append({
            "basis_item_id": str(item.basis_item_id),
            "sequence": item.sequence,
            "evidence_asset_id": str(item.evidence_asset_id),
            "evidence_link_id": str(item.evidence_link_id) if item.evidence_link_id else None,
            "disposition": item.disposition,
            "disposition_reason": item.disposition_reason,
            "captured_state": item.snapshot_data,
        })
    return {
        "snapshot_id": str(snapshot.snapshot_id),
        "decision_id": str(snapshot.decision_id),
        "captured_by_id": snapshot.captured_by_id,
        "captured_at": snapshot.captured_at.isoformat(),
        "recorded_at": snapshot.recorded_at.isoformat(),
        "decision_snapshot": snapshot.decision_snapshot,
        "snapshot_hash": snapshot.snapshot_hash,
        "integrity": verify_snapshot_hash(snapshot),
        "items": items,
    }


@require_POST
@_authenticated
def decision_create(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"detail": "Request body must be valid JSON."}, status=400)

    occurred_at = None
    raw_occurred_at = payload.get("occurred_at")
    if raw_occurred_at:
        occurred_at = parse_datetime(raw_occurred_at)
        if occurred_at is None:
            return JsonResponse({"detail": "occurred_at must be an ISO 8601 datetime."}, status=400)
        if is_naive(occurred_at):
            occurred_at = make_aware(occurred_at)

    try:
        decision, snapshot = record_decision_with_basis(
            project_id=payload.get("project_id"),
            target_type=payload.get("target_type"),
            target_record_id=payload.get("target_record_id"),
            target_revision_id=payload.get("target_revision_id"),
            decision_kind=payload.get("decision_kind"),
            outcome=payload.get("outcome"),
            conditions=payload.get("conditions", ""),
            comments=payload.get("comments", ""),
            decided_by=request.user,
            occurred_at=occurred_at,
            items=payload.get("items"),
        )
    except DecisionRecordingError as exc:
        return JsonResponse({"detail": str(exc)}, status=400)

    return JsonResponse({
        "decision": _serialise_decision(decision),
        "basis_snapshot": _serialise_basis(snapshot),
        "authority_notice": (
            "Formal ApprovalAuthority and ProjectMembership checks are not implemented. "
            "This record identifies the acting user but does not establish that the decision was authorised."
        ),
    }, status=201)


@require_GET
@_authenticated
def decision_reconstruction_export(request, decision_id):
    decision = _decision_visible_or_404(request, decision_id)
    package = build_decision_reconstruction_package(decision.basis_snapshot)
    response = JsonResponse(package, json_dumps_params={"indent": 2})
    response["Content-Disposition"] = (
        f'attachment; filename="decision-reconstruction-{decision_id}.json"'
    )
    response["X-Content-Type-Options"] = "nosniff"
    return response


@require_GET
@_authenticated
def decision_detail(request, decision_id):
    decision = _decision_visible_or_404(request, decision_id)
    return JsonResponse({
        "decision": _serialise_decision(decision),
        "basis_snapshot": _serialise_basis(decision.basis_snapshot),
    })
