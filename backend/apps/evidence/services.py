"""Evidence registration and integrity services."""
import hashlib
from pathlib import Path
from django.conf import settings
from django.core.files.storage import default_storage
from django.db import transaction, IntegrityError
from django.utils import timezone
from .models import EvidenceAsset

class EvidenceRegistrationError(ValueError):
    """Raised when an upload cannot be registered under MVP rules."""

def _sha256_stream(file_object):
    digest = hashlib.sha256()
    for chunk in iter(lambda: file_object.read(1024 * 1024), b""):
        digest.update(chunk)
    return digest.hexdigest()

def hash_uploaded_file(uploaded_file):
    """Hash an upload and rewind it so Django can subsequently store it."""
    uploaded_file.seek(0)
    digest = hashlib.sha256()
    for chunk in uploaded_file.chunks():
        digest.update(chunk)
    uploaded_file.seek(0)
    return digest.hexdigest()

@transaction.atomic
def register_evidence(*, project_id, uploaded_file, uploaded_by, captured_at=None,
                      source_device_or_import_method="", provenance_trust_level=EvidenceAsset.TRUST_UNKNOWN):
    if uploaded_file is None:
        raise EvidenceRegistrationError("A file is required.")
    if uploaded_file.size <= 0:
        raise EvidenceRegistrationError("Empty files cannot be registered.")
    if uploaded_file.size > settings.EVIDENCE_MAX_UPLOAD_BYTES:
        raise EvidenceRegistrationError("The uploaded file exceeds the configured size limit.")
    if provenance_trust_level not in {EvidenceAsset.TRUST_UNKNOWN, EvidenceAsset.TRUST_SELF_REPORTED}:
        raise EvidenceRegistrationError("Only unknown or self-reported provenance can be supplied at registration.")

    original_name = Path(uploaded_file.name or "evidence").name[:255]
    media_type = (getattr(uploaded_file, "content_type", None) or "application/octet-stream")[:127]
    content_hash = hash_uploaded_file(uploaded_file)
    asset = EvidenceAsset(
        project_id=project_id, file=uploaded_file, file_name=original_name,
        media_type=media_type, file_size=uploaded_file.size, content_hash=content_hash,
        captured_at=captured_at,
        source_device_or_import_method=source_device_or_import_method[:4000],
        provenance_trust_level=provenance_trust_level, uploaded_by=uploaded_by,
    )
    try:
        asset.save(force_insert=True)
    except Exception:
        if asset.file and asset.file.name:
            default_storage.delete(asset.file.name)
        raise
    return asset

def verify_evidence_integrity(asset):
    """Compare stored bytes with the SHA-256 captured at registration."""
    try:
        with default_storage.open(asset.storage_object_key, "rb") as stored_file:
            actual_hash = _sha256_stream(stored_file)
    except (FileNotFoundError, OSError):
        return {"status": "missing", "expected_sha256": asset.content_hash,
                "actual_sha256": None, "matches": False, "checked_at": timezone.now()}
    matches = actual_hash == asset.content_hash
    return {"status": "verified" if matches else "mismatch",
            "expected_sha256": asset.content_hash, "actual_sha256": actual_hash,
            "matches": matches, "checked_at": timezone.now()}



class EvidenceLinkError(ValueError):
    """Raised when an evidence relationship cannot be created or withdrawn."""


@transaction.atomic
def create_evidence_link(*, evidence_asset, target_type, target_record_id,
                         target_revision_id, purpose, created_by):
    """Create one relationship; the asset itself is never copied or modified."""
    from .models import EvidenceLink
    from django.core.exceptions import ValidationError

    allowed_purposes = {choice[0] for choice in EvidenceLink.PURPOSE_CHOICES}
    target_type = (target_type or "").strip()
    if not target_type or len(target_type) > 80:
        raise EvidenceLinkError("target_type is required and must not exceed 80 characters.")
    if purpose not in allowed_purposes:
        raise EvidenceLinkError("purpose must be supports, contradicts or context.")
    if not target_record_id or not target_revision_id:
        raise EvidenceLinkError("Both target_record_id and target_revision_id are required.")
    # WP03 uses the existing EvidenceLink target mechanism, but these new
    # target types receive explicit existence, revision and project validation.
    wp03_target_types = {
        "unresolved_scope_assertion",
        "unresolved_scope_assertion_resolution",
        "approval_authority_scope_source_mapping",
    }
    if target_type in wp03_target_types:
        from apps.history.grants import (
            UnresolvedScopeAssertion,
            UnresolvedScopeAssertionResolution,
            ApprovalAuthorityScopeSourceMapping,
        )
        target = None
        target_project_id = None
        target_revision_id_expected = None
        if target_type == "unresolved_scope_assertion":
            target = UnresolvedScopeAssertion.objects.filter(pk=target_record_id).first()
            if target:
                target_project_id = target.project_id
                target_revision_id_expected = target.revision_id
        elif target_type == "unresolved_scope_assertion_resolution":
            target = UnresolvedScopeAssertionResolution.objects.select_related("assertion").filter(
                pk=target_record_id
            ).first()
            if target:
                target_project_id = target.project_id
                target_revision_id_expected = target.assertion.revision_id
        else:
            target = ApprovalAuthorityScopeSourceMapping.objects.filter(pk=target_record_id).first()
            if target:
                target_project_id = target.project_id
                target_revision_id_expected = target.revision_id
        if target is None:
            raise EvidenceLinkError("The WP03 EvidenceLink target does not exist.")
        if target_project_id != evidence_asset.project_id:
            raise EvidenceLinkError("WP03 EvidenceLink target and EvidenceAsset must share one project.")
        if str(target_revision_id_expected) != str(target_revision_id):
            raise EvidenceLinkError("WP03 EvidenceLink must reference the target's exact grant revision.")

    link = EvidenceLink(
        evidence_asset=evidence_asset,
        target_type=target_type,
        target_record_id=target_record_id,
        target_revision_id=target_revision_id,
        purpose=purpose,
        created_by=created_by,
    )
    try:
        link.full_clean()
        link.save(force_insert=True)
    except ValidationError as exc:
        raise EvidenceLinkError(str(exc)) from exc
    return link


@transaction.atomic
def withdraw_evidence_link(*, evidence_link_id, withdrawn_by, reason):
    """Withdraw only the relationship, retaining its target and asset history."""
    from .models import EvidenceLink
    from django.core.exceptions import ValidationError

    reason = (reason or "").strip()
    if not reason:
        raise EvidenceLinkError("A withdrawal reason is required.")
    try:
        link = EvidenceLink.objects.select_for_update().get(pk=evidence_link_id)
    except EvidenceLink.DoesNotExist as exc:
        raise EvidenceLinkError("EvidenceLink was not found.") from exc
    if link.withdrawn_at is not None:
        raise EvidenceLinkError("EvidenceLink has already been withdrawn.")
    occurred_at = timezone.now()
    from .models import EvidenceLinkWithdrawal
    try:
        # The domain event is authoritative for historical reconstruction.
        # Convenience fields remain a current-state projection for API compatibility.
        EvidenceLinkWithdrawal.objects.create(
            evidence_link=link,
            project_id=link.evidence_asset.project_id,
            actor=withdrawn_by,
            actor_kind="individual",
            actor_display_name=(
                withdrawn_by.get_full_name().strip()
                or withdrawn_by.get_username()
            ),
            occurred_at=occurred_at,
            time_quality="exact",
            source_reference=f"EvidenceLink:{link.evidence_link_id}",
            reason=reason,
        )
        link.withdrawn_at = occurred_at
        link.withdrawn_by = withdrawn_by
        link.withdrawal_reason = reason
        link.save(update_fields=["withdrawn_at", "withdrawn_by", "withdrawal_reason"])
    except (ValidationError, IntegrityError) as exc:
        raise EvidenceLinkError(str(exc)) from exc
    return link


class EvidenceSupersessionError(ValueError):
    """Raised when an evidence replacement cannot be recorded."""


@transaction.atomic
def replace_evidence_asset(*, original_asset_id, uploaded_file, superseded_by,
                           reason, occurred_at=None, captured_at=None,
                           source_device_or_import_method="",
                           provenance_trust_level=EvidenceAsset.TRUST_UNKNOWN):
    """Register a distinct replacement asset and an immutable supersession event."""
    from django.core.exceptions import ValidationError
    from django.db import IntegrityError
    from .models import EvidenceSupersession

    reason = (reason or "").strip()
    if not reason:
        raise EvidenceSupersessionError("A supersession reason is required.")
    try:
        original = EvidenceAsset.objects.select_for_update().get(pk=original_asset_id)
    except EvidenceAsset.DoesNotExist as exc:
        raise EvidenceSupersessionError("The original evidence asset was not found.") from exc

    if EvidenceSupersession.objects.filter(original_asset=original).exists():
        raise EvidenceSupersessionError("The original asset has already been superseded.")
    occurred_at = occurred_at or timezone.now()
    if occurred_at < original.uploaded_at:
        raise EvidenceSupersessionError("Supersession cannot occur before the original asset was registered.")

    try:
        replacement = register_evidence(
            project_id=original.project_id,
            uploaded_file=uploaded_file,
            uploaded_by=superseded_by,
            captured_at=captured_at,
            source_device_or_import_method=source_device_or_import_method,
            provenance_trust_level=provenance_trust_level,
        )
    except EvidenceRegistrationError as exc:
        raise EvidenceSupersessionError(str(exc)) from exc
    try:
        event = EvidenceSupersession(
            original_asset=original,
            replacement_asset=replacement,
            superseded_by=superseded_by,
            reason=reason,
            occurred_at=occurred_at,
        )
        event.save(force_insert=True)
    except (ValidationError, IntegrityError) as exc:
        if replacement.storage_object_key:
            default_storage.delete(replacement.storage_object_key)
        raise EvidenceSupersessionError(str(exc)) from exc
    except Exception:
        if replacement.storage_object_key:
            default_storage.delete(replacement.storage_object_key)
        raise
    return replacement, event
