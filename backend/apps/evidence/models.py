"""Evidence asset identity and immutable file metadata."""
import re
import uuid
from pathlib import Path
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

def evidence_upload_path(instance, filename):
    """Use an opaque project-scoped key, never a client-supplied path."""
    suffix = Path(filename or "").suffix.lower()
    if not re.fullmatch(r"\.[a-z0-9]{1,10}", suffix):
        suffix = ""
    return f"evidence/{instance.project_id}/{instance.evidence_asset_id}{suffix}"

class EvidenceAsset(models.Model):
    """One registered file. File identity and registration metadata are immutable."""
    TRUST_UNKNOWN = "unknown"
    TRUST_SELF_REPORTED = "self_reported"
    TRUST_INDEPENDENTLY_VERIFIED = "independently_verified"
    TRUST_CHOICES = [
        (TRUST_UNKNOWN, "Unknown"),
        (TRUST_SELF_REPORTED, "Self-reported"),
        (TRUST_INDEPENDENTLY_VERIFIED, "Independently verified"),
    ]
    evidence_asset_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    file = models.FileField(upload_to=evidence_upload_path, max_length=512)
    file_name = models.CharField(max_length=255)
    media_type = models.CharField(max_length=127, default="application/octet-stream")
    file_size = models.PositiveBigIntegerField()
    storage_object_key = models.CharField(max_length=512, blank=True)
    content_hash = models.CharField(max_length=64, db_index=True)
    captured_at = models.DateTimeField(null=True, blank=True)
    source_device_or_import_method = models.TextField(blank=True)
    provenance_trust_level = models.CharField(max_length=32, choices=TRUST_CHOICES, default=TRUST_UNKNOWN)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="uploaded_evidence_assets")

    class Meta:
        ordering = ["-uploaded_at", "evidence_asset_id"]
        indexes = [models.Index(fields=["project_id", "uploaded_at"], name="evidence_project_time_idx")]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("EvidenceAsset registration records are immutable; create a new asset.")
        if self.file and not self.storage_object_key:
            self.storage_object_key = evidence_upload_path(self, self.file.name)
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Evidence assets cannot be deleted through the application; retention policy is pending.")

    def __str__(self):
        return f"{self.evidence_asset_id} — {self.file_name}"
