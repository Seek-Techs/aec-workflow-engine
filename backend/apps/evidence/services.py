"""Evidence registration and integrity services."""
import hashlib
from pathlib import Path
from django.conf import settings
from django.core.files.storage import default_storage
from django.db import transaction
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
