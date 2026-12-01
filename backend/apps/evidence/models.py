"""Evidence asset identity and immutable file metadata."""
import re
import uuid
from pathlib import Path
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from apps.history.models import HistoricalEventMixin

def evidence_upload_path(instance, filename):
    """Use an opaque project-scoped key, never a client-supplied path."""
    suffix = Path(filename or "").suffix.lower()
    if not re.fullmatch(r"\\.[a-z0-9]{1,10}", suffix):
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

    @property
    def lifecycle_status(self):
        return "superseded" if EvidenceSupersession.objects.filter(original_asset=self).exists() else "registered"

    @property
    def supersedes_asset_id(self):
        event = EvidenceSupersession.objects.filter(replacement_asset=self).only("original_asset_id").first()
        return event.original_asset_id if event else None

    @property
    def superseded_by_asset_id(self):
        event = EvidenceSupersession.objects.filter(original_asset=self).only("replacement_asset_id").first()
        return event.replacement_asset_id if event else None

    def __str__(self):
        return f"{self.evidence_asset_id} — {self.file_name}"


class EvidenceLink(models.Model):
    """A historically retained relationship between one asset and one exact target revision."""
    PURPOSE_SUPPORTS = "supports"
    PURPOSE_CONTRADICTS = "contradicts"
    PURPOSE_CONTEXT = "context"
    PURPOSE_CHOICES = [
        (PURPOSE_SUPPORTS, "Supports"),
        (PURPOSE_CONTRADICTS, "Contradicts"),
        (PURPOSE_CONTEXT, "Context"),
    ]

    evidence_link_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    evidence_asset = models.ForeignKey(EvidenceAsset, on_delete=models.PROTECT, related_name="evidence_links")
    target_type = models.CharField(max_length=80)
    target_record_id = models.UUIDField()
    target_revision_id = models.UUIDField()
    purpose = models.CharField(max_length=16, choices=PURPOSE_CHOICES)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_evidence_links")
    created_at = models.DateTimeField(auto_now_add=True)
    withdrawn_at = models.DateTimeField(null=True, blank=True)
    withdrawn_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True,
        related_name="withdrawn_evidence_links",
    )
    withdrawal_reason = models.TextField(blank=True)

    class Meta:
        ordering = ["created_at", "evidence_link_id"]
        indexes = [
            models.Index(fields=["evidence_asset", "created_at"], name="evidlink_asset_time_idx"),
            models.Index(fields=["target_type", "target_record_id", "target_revision_id"], name="evidlink_target_idx"),
        ]

    def save(self, *args, **kwargs):
        if self._state.adding:
            if self.withdrawn_at or self.withdrawn_by_id or self.withdrawal_reason:
                raise ValidationError("A new EvidenceLink cannot be created already withdrawn.")
            return super().save(*args, **kwargs)

        previous = type(self).objects.get(pk=self.pk)
        immutable_fields = (
            "evidence_asset_id", "target_type", "target_record_id",
            "target_revision_id", "purpose", "created_by_id", "created_at",
        )
        if any(getattr(previous, field) != getattr(self, field) for field in immutable_fields):
            raise ValidationError("EvidenceLink identity and target details are immutable.")
        if previous.withdrawn_at is not None:
            raise ValidationError("A withdrawn EvidenceLink cannot be changed.")
        if not self.withdrawn_at or not self.withdrawn_by_id or not self.withdrawal_reason.strip():
            raise ValidationError("Withdrawal requires a timestamp, actor and reason.")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("EvidenceLinks cannot be deleted; withdraw the relationship with a reason.")

    @property
    def is_withdrawn(self):
        return self.withdrawn_at is not None



class EvidenceSupersession(models.Model):
    """Immutable event recording that one evidence asset was replaced by another."""
    evidence_supersession_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    original_asset = models.OneToOneField(
        EvidenceAsset, on_delete=models.PROTECT, related_name="supersession_event"
    )
    replacement_asset = models.OneToOneField(
        EvidenceAsset, on_delete=models.PROTECT, related_name="replacement_event"
    )
    superseded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="evidence_supersessions"
    )
    reason = models.TextField()
    occurred_at = models.DateTimeField()
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["recorded_at", "evidence_supersession_id"]

    def clean(self):
        super().clean()
        if not self.original_asset_id or not self.replacement_asset_id:
            return
        if self.original_asset_id == self.replacement_asset_id:
            raise ValidationError("An evidence asset cannot supersede itself.")
        if self.original_asset.project_id != self.replacement_asset.project_id:
            raise ValidationError("Original and replacement assets must belong to the same project.")
        if not (self.reason or "").strip():
            raise ValidationError("A supersession reason is required.")
        if self.occurred_at and self.original_asset.uploaded_at and self.occurred_at < self.original_asset.uploaded_at:
            raise ValidationError("Supersession cannot occur before the original asset was registered.")
        if self._state.adding:
            if EvidenceSupersession.objects.filter(original_asset_id=self.original_asset_id).exists():
                raise ValidationError("The original asset already has a replacement.")
            # Walk backwards through the chain to prevent a cycle.
            cursor_id = self.original_asset_id
            seen = set()
            while cursor_id and cursor_id not in seen:
                seen.add(cursor_id)
                prior = EvidenceSupersession.objects.filter(
                    replacement_asset_id=cursor_id
                ).only("original_asset_id").first()
                if not prior:
                    break
                cursor_id = prior.original_asset_id
                if cursor_id == self.replacement_asset_id:
                    raise ValidationError("Supersession would create a cycle.")
            # A back-entered event must not occur after the replacement was itself superseded.
            later_event = EvidenceSupersession.objects.filter(
                original_asset_id=self.replacement_asset_id
            ).only("occurred_at").first()
            if later_event and self.occurred_at and self.occurred_at > later_event.occurred_at:
                raise ValidationError("Supersession events in an asset chain must be chronologically consistent.")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("EvidenceSupersession events are immutable; record a new event if correction is required.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("EvidenceSupersession history cannot be deleted through the application.")


class EvidenceLinkWithdrawal(HistoricalEventMixin):
    """Immutable, project-scoped withdrawal event using the shared history contract.

    The actor field is authoritative. Legacy withdrawn_by accessors preserve
    compatibility while the historical actor snapshot remains independently
    retained.
    """

    evidence_link = models.OneToOneField(
        EvidenceLink, on_delete=models.PROTECT, related_name="withdrawal_event"
    )

    class Meta(HistoricalEventMixin.Meta):
        abstract = False
        ordering = ["occurred_at", "recorded_at", "event_id"]

    @property
    def withdrawn_by(self):
        return self.actor

    @property
    def withdrawn_by_id(self):
        return self.actor_id

    def clean(self):
        super().clean()
        if not (self.reason or "").strip():
            raise ValidationError({"reason": "A withdrawal reason is required."})
        if self.evidence_link_id:
            asset_project_id = self.evidence_link.evidence_asset.project_id
            if self.project_id != asset_project_id:
                raise ValidationError({
                    "project_id": "EvidenceLinkWithdrawal must use the linked evidence asset's project."
                })

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("EvidenceLinkWithdrawal events are immutable.")
        self.validate_attribution()
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("EvidenceLinkWithdrawal history cannot be deleted through the application.")
