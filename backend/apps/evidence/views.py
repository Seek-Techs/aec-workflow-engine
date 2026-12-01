"""Authenticated evidence registration and retrieval endpoints."""
from functools import wraps
from django.core.files.storage import default_storage
from django.http import FileResponse, JsonResponse, Http404
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_datetime
from django.utils.timezone import is_naive, make_aware
from django.views.decorators.http import require_GET, require_POST
from .models import EvidenceAsset, EvidenceLink, EvidenceSupersession
from .services import (EvidenceRegistrationError, register_evidence, verify_evidence_integrity,\n                       EvidenceLinkError, create_evidence_link, withdraw_evidence_link,\n                       EvidenceSupersessionError, replace_evidence_asset)

def _authenticated(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"detail": "Authentication required."}, status=401)
        return view(request, *args, **kwargs)
    return wrapped

def _visible_asset_or_404(request, evidence_id):
    asset = get_object_or_404(EvidenceAsset, evidence_asset_id=evidence_id)
    # Interim guard until ProjectMembership and organisation scoping are implemented.
    if asset.uploaded_by_id != request.user.pk and not (request.user.is_staff or request.user.is_superuser):
        raise Http404
    return asset

def _serialise_asset(asset, integrity):
    return {
        "evidence_asset_id": str(asset.evidence_asset_id),
        "project_id": str(asset.project_id),
        "file_name": asset.file_name,
        "media_type": asset.media_type,
        "file_size": asset.file_size,
        "storage_object_key": asset.storage_object_key,
        "content_hash": asset.content_hash,
        "hash_algorithm": "SHA-256",
        "captured_at": asset.captured_at.isoformat() if asset.captured_at else None,
        "source_device_or_import_method": asset.source_device_or_import_method,
        "provenance_trust_level": asset.provenance_trust_level,
        "uploaded_at": asset.uploaded_at.isoformat(),
        "uploaded_by_id": asset.uploaded_by_id,
        "lifecycle_status": asset.lifecycle_status,
        "supersedes_asset_id": str(asset.supersedes_asset_id) if asset.supersedes_asset_id else None,
        "superseded_by_asset_id": str(asset.superseded_by_asset_id) if asset.superseded_by_asset_id else None,
        "integrity": {
            "status": integrity["status"], "matches": integrity["matches"],
            "expected_sha256": integrity["expected_sha256"],
            "actual_sha256": integrity["actual_sha256"],
            "checked_at": integrity["checked_at"].isoformat(),
        },
    }

@require_POST
@_authenticated
def evidence_register(request):
    from uuid import UUID
    try:
        project_id = UUID(request.POST.get("project_id", ""))
    except (ValueError, TypeError, AttributeError):
        return JsonResponse({"detail": "project_id must be a valid UUID."}, status=400)

    captured_at = None
    raw_captured_at = request.POST.get("captured_at", "").strip()
    if raw_captured_at:
        captured_at = parse_datetime(raw_captured_at)
        if captured_at is None:
            return JsonResponse({"detail": "captured_at must be an ISO 8601 datetime."}, status=400)
        if is_naive(captured_at):
            captured_at = make_aware(captured_at)

    try:
        asset = register_evidence(
            project_id=project_id, uploaded_file=request.FILES.get("file"),
            uploaded_by=request.user, captured_at=captured_at,
            source_device_or_import_method=request.POST.get("source_device_or_import_method", ""),
            provenance_trust_level=request.POST.get("provenance_trust_level", EvidenceAsset.TRUST_UNKNOWN),
        )
    except EvidenceRegistrationError as exc:
        return JsonResponse({"detail": str(exc)}, status=400)

    return JsonResponse({
        "evidence": _serialise_asset(asset, verify_evidence_integrity(asset)),
        "download_url": f"/api/evidence/{asset.evidence_asset_id}/download/",
    }, status=201)

@require_GET
@_authenticated
def evidence_detail(request, evidence_id):
    asset = _visible_asset_or_404(request, evidence_id)
    integrity = verify_evidence_integrity(asset)
    return JsonResponse({"evidence": _serialise_asset(asset, integrity)},
                         status=200 if integrity["matches"] else 409)

@require_GET
@_authenticated
def evidence_download(request, evidence_id):
    asset = _visible_asset_or_404(request, evidence_id)
    integrity = verify_evidence_integrity(asset)
    if not integrity["matches"]:
        return JsonResponse({
            "detail": "Evidence integrity verification failed; file retrieval was refused.",
            "integrity_status": integrity["status"],
        }, status=409)
    response = FileResponse(
        default_storage.open(asset.storage_object_key, "rb"),
        as_attachment=True, filename=asset.file_name,
        content_type="application/octet-stream",
    )
    response["X-Content-Type-Options"] = "nosniff"
    return response



from uuid import UUID
from .models import EvidenceLink
from .services import EvidenceLinkError, create_evidence_link, withdraw_evidence_link


def _serialise_link(link):
    return {
        "evidence_link_id": str(link.evidence_link_id),
        "evidence_asset_id": str(link.evidence_asset_id),
        "project_id": str(link.evidence_asset.project_id),
        "target_type": link.target_type,
        "target_record_id": str(link.target_record_id),
        "target_revision_id": str(link.target_revision_id),
        "purpose": link.purpose,
        "created_by_id": link.created_by_id,
        "created_at": link.created_at.isoformat(),
        "status": "withdrawn" if link.is_withdrawn else "active",
        "withdrawn_at": link.withdrawn_at.isoformat() if link.withdrawn_at else None,
        "withdrawn_by_id": link.withdrawn_by_id,
        "withdrawal_reason": link.withdrawal_reason,
    }


@require_GET
@_authenticated
def evidence_link_list(request, evidence_id):
    asset = _visible_asset_or_404(request, evidence_id)
    links = EvidenceLink.objects.filter(evidence_asset=asset).select_related(
        "evidence_asset", "created_by", "withdrawn_by"
    )
    return JsonResponse({"evidence_links": [_serialise_link(link) for link in links]})


@require_POST
@_authenticated
def evidence_link_create(request, evidence_id):
    asset = _visible_asset_or_404(request, evidence_id)
    try:
        target_record_id = UUID(request.POST.get("target_record_id", ""))
        target_revision_id = UUID(request.POST.get("target_revision_id", ""))
    except (ValueError, TypeError, AttributeError):
        return JsonResponse({"detail": "target_record_id and target_revision_id must be valid UUIDs."}, status=400)
    try:
        link = create_evidence_link(
            evidence_asset=asset,
            target_type=request.POST.get("target_type", ""),
            target_record_id=target_record_id,
            target_revision_id=target_revision_id,
            purpose=request.POST.get("purpose", ""),
            created_by=request.user,
        )
    except EvidenceLinkError as exc:
        return JsonResponse({"detail": str(exc)}, status=400)
    return JsonResponse({"evidence_link": _serialise_link(link)}, status=201)


@require_POST
@_authenticated
def evidence_link_withdraw(request, evidence_link_id):
    link = get_object_or_404(
        EvidenceLink.objects.select_related("evidence_asset"),
        evidence_link_id=evidence_link_id,
    )
    # The same interim uploader/staff rule applies to linked evidence.
    if link.evidence_asset.uploaded_by_id != request.user.pk and not (request.user.is_staff or request.user.is_superuser):
        raise Http404
    try:
        withdrawn = withdraw_evidence_link(
            evidence_link_id=link.evidence_link_id,
            withdrawn_by=request.user,
            reason=request.POST.get("reason", ""),
        )
    except EvidenceLinkError as exc:
        status = 409 if "already been withdrawn" in str(exc) else 400
        if "not found" in str(exc):
            status = 404
        return JsonResponse({"detail": str(exc)}, status=status)
    return JsonResponse({"evidence_link": _serialise_link(withdrawn)})


@require_POST
@_authenticated
def evidence_replace(request, evidence_id):
    original = _visible_asset_or_404(request, evidence_id)
    occurred_at = None
    raw_occurred_at = request.POST.get("occurred_at", "").strip()
    if raw_occurred_at:
        occurred_at = parse_datetime(raw_occurred_at)
        if occurred_at is None:
            return JsonResponse({"detail": "occurred_at must be an ISO 8601 datetime."}, status=400)
        if is_naive(occurred_at):
            occurred_at = make_aware(occurred_at)

    captured_at = None
    raw_captured_at = request.POST.get("captured_at", "").strip()
    if raw_captured_at:
        captured_at = parse_datetime(raw_captured_at)
        if captured_at is None:
            return JsonResponse({"detail": "captured_at must be an ISO 8601 datetime."}, status=400)
        if is_naive(captured_at):
            captured_at = make_aware(captured_at)

    try:
        replacement, event = replace_evidence_asset(
            original_asset_id=original.evidence_asset_id,
            uploaded_file=request.FILES.get("file"),
            superseded_by=request.user,
            reason=request.POST.get("reason", ""),
            occurred_at=occurred_at,
            captured_at=captured_at,
            source_device_or_import_method=request.POST.get("source_device_or_import_method", ""),
            provenance_trust_level=request.POST.get("provenance_trust_level", EvidenceAsset.TRUST_UNKNOWN),
        )
    except EvidenceSupersessionError as exc:
        return JsonResponse({"detail": str(exc)}, status=400)
    return JsonResponse({
        "original_evidence": _serialise_asset(original, verify_evidence_integrity(original)),
        "replacement_evidence": _serialise_asset(replacement, verify_evidence_integrity(replacement)),
        "supersession": _serialise_supersession(event),
    }, status=201)


def _serialise_supersession(event):
    return {
        "evidence_supersession_id": str(event.evidence_supersession_id),
        "original_asset_id": str(event.original_asset_id),
        "replacement_asset_id": str(event.replacement_asset_id),
        "superseded_by_id": event.superseded_by_id,
        "reason": event.reason,
        "occurred_at": event.occurred_at.isoformat(),
        "recorded_at": event.recorded_at.isoformat(),
    }


@require_GET
@_authenticated
def evidence_history(request, evidence_id):
    asset = _visible_asset_or_404(request, evidence_id)
    raw_at = request.GET.get("at", "").strip()
    if not raw_at:
        return JsonResponse({"detail": "The 'at' ISO 8601 datetime query parameter is required."}, status=400)
    at = parse_datetime(raw_at)
    if at is None:
        return JsonResponse({"detail": "at must be an ISO 8601 datetime."}, status=400)
    if is_naive(at):
        at = make_aware(at)

    view = request.GET.get("view", "as_known_then")
    if view not in {"as_known_then", "as_now_understood"}:
        return JsonResponse({"detail": "view must be as_known_then or as_now_understood."}, status=400)
    event_time_field = "recorded_at" if view == "as_known_then" else "occurred_at"

    if asset.uploaded_at > at:
        state = "not_yet_registered"
        outgoing = None
        incoming = None
    else:
        outgoing = EvidenceSupersession.objects.filter(
            original_asset=asset, **{f"{event_time_field}__lte": at}
        ).select_related("replacement_asset", "superseded_by").first()
        incoming = EvidenceSupersession.objects.filter(
            replacement_asset=asset, **{f"{event_time_field}__lte": at}
        ).select_related("original_asset", "superseded_by").first()
        state = "superseded" if outgoing else "registered"

    return JsonResponse({
        "evidence_asset_id": str(asset.evidence_asset_id),
        "view": view,
        "at": at.isoformat(),
        "state_at": state,
        "supersedes_asset_id": str(incoming.original_asset_id) if incoming else None,
        "superseded_by_asset_id": str(outgoing.replacement_asset_id) if outgoing else None,
        "supersession_events": [
            _serialise_supersession(event)
            for event in [incoming, outgoing] if event is not None
        ],
    })


