"""Atomic decision recording and evidence-basis snapshot services."""
import hashlib
import json
from uuid import UUID

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.evidence.models import EvidenceAsset, EvidenceLink, EvidenceSupersession
from apps.evidence.services import verify_evidence_integrity
from .models import DecisionBasisItem, DecisionBasisSnapshot, ReviewDecision


class DecisionRecordingError(ValueError):
    """Raised when a decision or its evidence basis cannot be recorded."""


def _iso(value):
    return value.isoformat() if value else None


def _supersession_payload(event):
    if event is None:
        return None
    return {
        "evidence_supersession_id": str(event.evidence_supersession_id),
        "original_asset_id": str(event.original_asset_id),
        "replacement_asset_id": str(event.replacement_asset_id),
        "superseded_by_id": event.superseded_by_id,
        "reason": event.reason,
        "occurred_at": _iso(event.occurred_at),
        "recorded_at": _iso(event.recorded_at),
    }


def _capture_item(*, asset, link, disposition, reason):
    integrity = verify_evidence_integrity(asset)
    incoming = EvidenceSupersession.objects.filter(replacement_asset=asset).select_related(
        "original_asset", "superseded_by"
    ).first()
    outgoing = EvidenceSupersession.objects.filter(original_asset=asset).select_related(
        "replacement_asset", "superseded_by"
    ).first()
    link_data = None
    if link is not None:
        link_data = {
            "evidence_link_id": str(link.evidence_link_id),
            "target_type": link.target_type,
            "target_record_id": str(link.target_record_id),
            "target_revision_id": str(link.target_revision_id),
            "purpose": link.purpose,
            "created_by_id": link.created_by_id,
            "created_at": _iso(link.created_at),
            "status_at_capture": "withdrawn" if link.is_withdrawn else "active",
            "withdrawn_at": _iso(link.withdrawn_at),
            "withdrawn_by_id": link.withdrawn_by_id,
            "withdrawal_reason": link.withdrawal_reason,
        }
    return {
        "evidence_asset_id": str(asset.evidence_asset_id),
        "project_id": str(asset.project_id),
        "file_name": asset.file_name,
        "media_type": asset.media_type,
        "file_size": asset.file_size,
        "content_hash": asset.content_hash,
        "hash_algorithm": "SHA-256",
        "captured_at": _iso(asset.captured_at),
        "source_device_or_import_method": asset.source_device_or_import_method,
        "provenance_trust_level": asset.provenance_trust_level,
        "uploaded_at": _iso(asset.uploaded_at),
        "uploaded_by_id": asset.uploaded_by_id,
        "integrity_at_capture": {
            "status": integrity["status"],
            "matches": integrity["matches"],
            "expected_sha256": integrity["expected_sha256"],
            "actual_sha256": integrity["actual_sha256"],
            "checked_at": _iso(integrity["checked_at"]),
        },
        "lifecycle_status_at_capture": "superseded" if outgoing else "registered",
        "supersedes_asset_id_at_capture": str(incoming.original_asset_id) if incoming else None,
        "superseded_by_asset_id_at_capture": str(outgoing.replacement_asset_id) if outgoing else None,
        "incoming_supersession_at_capture": _supersession_payload(incoming),
        "outgoing_supersession_at_capture": _supersession_payload(outgoing),
        "evidence_link": link_data,
        "link_status_at_capture": (
            ("withdrawn" if link.is_withdrawn else "active") if link is not None else "not_linked"
        ),
        "disposition": disposition,
        "disposition_reason": reason,
    }


def _canonical_hash(decision_snapshot, items, captured_by_id, captured_at):
    payload = {
        "decision": decision_snapshot,
        "items": items,
        "captured_by_id": captured_by_id,
        "captured_at": _iso(captured_at),
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def verify_snapshot_hash(snapshot):
    items = [{
        "sequence": item.sequence,
        "evidence_asset_id": str(item.evidence_asset_id),
        "evidence_link_id": str(item.evidence_link_id) if item.evidence_link_id else None,
        "disposition": item.disposition,
        "disposition_reason": item.disposition_reason,
        "snapshot_data": item.snapshot_data,
    } for item in snapshot.items.all()]
    actual = _canonical_hash(
        snapshot.decision_snapshot, items, snapshot.captured_by_id, snapshot.captured_at
    )
    return {"status": "verified" if actual == snapshot.snapshot_hash else "mismatch",
            "matches": actual == snapshot.snapshot_hash, "expected_sha256": snapshot.snapshot_hash,
            "actual_sha256": actual}


def _canonical_json_sha256(payload):
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def build_decision_reconstruction_package(snapshot, *, exported_at=None):
    """Build a portable package exclusively from frozen decision/snapshot records.

    This function intentionally does not query EvidenceAsset, EvidenceLink or
    EvidenceSupersession. Captured item state comes only from snapshot_data.
    """
    exported_at = exported_at or timezone.now()
    items = [{
        "basis_item_id": str(item.basis_item_id),
        "sequence": item.sequence,
        "evidence_asset_id": str(item.evidence_asset_id),
        "evidence_link_id": str(item.evidence_link_id) if item.evidence_link_id else None,
        "disposition": item.disposition,
        "disposition_reason": item.disposition_reason,
        "captured_state": item.snapshot_data,
    } for item in snapshot.items.all()]

    hash_items = [{
        "sequence": item["sequence"],
        "evidence_asset_id": item["evidence_asset_id"],
        "evidence_link_id": item["evidence_link_id"],
        "disposition": item["disposition"],
        "disposition_reason": item["disposition_reason"],
        "snapshot_data": item["captured_state"],
    } for item in items]
    actual_snapshot_hash = _canonical_hash(
        snapshot.decision_snapshot, hash_items, snapshot.captured_by_id, snapshot.captured_at
    )
    package = {
        "package_type": "aec-workflow.decision-reconstruction",
        "package_version": "1.0",
        "exported_at": _iso(exported_at),
        "decision": snapshot.decision_snapshot,
        "basis": {
            "snapshot_id": str(snapshot.snapshot_id),
            "decision_id": str(snapshot.decision_id),
            "captured_by_id": snapshot.captured_by_id,
            "captured_at": _iso(snapshot.captured_at),
            "recorded_at": _iso(snapshot.recorded_at),
            "snapshot_hash": snapshot.snapshot_hash,
            "items": items,
        },
        "snapshot_integrity": {
            "algorithm": "SHA-256",
            "expected": snapshot.snapshot_hash,
            "calculated": actual_snapshot_hash,
            "status": "verified" if actual_snapshot_hash == snapshot.snapshot_hash else "mismatch",
        },
    }
    package["package_integrity"] = {
        "algorithm": "SHA-256",
        "sha256": _canonical_json_sha256(package),
    }
    return package


@transaction.atomic
def record_decision_with_basis(*, project_id, target_type, target_record_id,
                               target_revision_id, decision_kind, outcome, conditions,
                               comments, decided_by, occurred_at, items):
    """Record a decision and its frozen evidence basis as one atomic operation."""
    if not isinstance(items, list) or not items:
        raise DecisionRecordingError("At least one evidence-basis item is required.")
    if any(not isinstance(item, dict) for item in items):
        raise DecisionRecordingError("Each evidence-basis item must be a JSON object.")
    try:
        project_uuid = UUID(str(project_id))
        target_record_uuid = UUID(str(target_record_id))
        target_revision_uuid = UUID(str(target_revision_id))
    except (ValueError, TypeError, AttributeError) as exc:
        raise DecisionRecordingError("Project, target record and target revision identifiers must be UUIDs.") from exc

    decision = ReviewDecision(
        project_id=project_uuid, target_type=(target_type or "").strip(),
        target_record_id=target_record_uuid, target_revision_id=target_revision_uuid,
        decision_kind=decision_kind, outcome=outcome, conditions=conditions or "",
        comments=comments or "", decided_by=decided_by, occurred_at=occurred_at or timezone.now(),
    )
    try:
        decision.save(force_insert=True)
    except ValidationError as exc:
        raise DecisionRecordingError(str(exc)) from exc

    captured_at = timezone.now()
    decision_snapshot = {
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
        "occurred_at": _iso(decision.occurred_at),
        "recorded_at": _iso(decision.recorded_at),
        "authority_verification_status": decision.authority_verification_status,
    }

    captured_items = []
    seen = set()
    for index, item in enumerate(items, start=1):
        try:
            asset_id = UUID(str(item.get("evidence_asset_id", "")))
            asset = EvidenceAsset.objects.select_related("uploaded_by").get(pk=asset_id)
        except (ValueError, TypeError, AttributeError, EvidenceAsset.DoesNotExist) as exc:
            raise DecisionRecordingError("Each item must reference an existing EvidenceAsset.") from exc
        if asset.project_id != project_uuid:
            raise DecisionRecordingError("All evidence assets must belong to the decision's project.")
        if asset.uploaded_by_id != decided_by.pk and not (decided_by.is_staff or decided_by.is_superuser):
            raise DecisionRecordingError("The decision-maker does not have access to one or more selected evidence assets.")

        raw_link_id = item.get("evidence_link_id")
        link = None
        if raw_link_id:
            try:
                link_id = UUID(str(raw_link_id))
                link = EvidenceLink.objects.select_related("evidence_asset").get(pk=link_id)
            except (ValueError, TypeError, AttributeError, EvidenceLink.DoesNotExist) as exc:
                raise DecisionRecordingError("The selected EvidenceLink does not exist.") from exc
            if link.evidence_asset_id != asset.evidence_asset_id:
                raise DecisionRecordingError("The selected EvidenceLink does not belong to the selected EvidenceAsset.")

        disposition = item.get("disposition", DecisionBasisItem.DISPOSITION_RELIED)
        if disposition not in {choice[0] for choice in DecisionBasisItem.DISPOSITION_CHOICES}:
            raise DecisionRecordingError("Invalid evidence-basis disposition.")
        reason = (item.get("disposition_reason") or "").strip()
        if disposition == DecisionBasisItem.DISPOSITION_NOT_RELIED and not reason:
            raise DecisionRecordingError("A reason is required for evidence considered but not relied upon.")
        identity = (str(asset.evidence_asset_id), str(link.evidence_link_id) if link else None)
        if identity in seen:
            raise DecisionRecordingError("The same asset/link pair cannot appear twice in one decision basis.")
        seen.add(identity)

        data = _capture_item(asset=asset, link=link, disposition=disposition, reason=reason)
        captured_items.append({
            "sequence": index, "asset": asset, "link": link,
            "disposition": disposition, "reason": reason, "snapshot_data": data,
        })

    hash_items = [{
        "sequence": row["sequence"],
        "evidence_asset_id": str(row["asset"].evidence_asset_id),
        "evidence_link_id": str(row["link"].evidence_link_id) if row["link"] else None,
        "disposition": row["disposition"],
        "disposition_reason": row["reason"],
        "snapshot_data": row["snapshot_data"],
    } for row in captured_items]
    digest = _canonical_hash(decision_snapshot, hash_items, decided_by.pk, captured_at)
    snapshot = DecisionBasisSnapshot.objects.create(
        decision=decision, captured_by=decided_by, captured_at=captured_at,
        decision_snapshot=decision_snapshot, snapshot_hash=digest,
    )
    try:
        for row in captured_items:
            DecisionBasisItem.objects.create(
                snapshot=snapshot, sequence=row["sequence"], evidence_asset=row["asset"],
                evidence_link=row["link"], disposition=row["disposition"],
                disposition_reason=row["reason"], snapshot_data=row["snapshot_data"],
            )
    except (ValidationError, IntegrityError) as exc:
        raise DecisionRecordingError(str(exc)) from exc
    return decision, snapshot
