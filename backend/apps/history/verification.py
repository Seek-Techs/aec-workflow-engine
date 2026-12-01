"""Relational, immutable evidence basis for verification attempts."""
import uuid
from django.core.exceptions import ValidationError
from django.db import models

from apps.history.models import VerificationAttempt


class VerificationAttemptEvidence(models.Model):
    """One registered EvidenceLink and its exact asset, frozen at verification time.

    Foreign keys preserve referential integrity. Snapshot columns preserve the
    link/asset state considered at capture time even if the live link is later
    withdrawn or the asset is later superseded.
    """

    verification_attempt_evidence_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    attempt = models.ForeignKey(
        VerificationAttempt, on_delete=models.PROTECT, related_name="evidence_items"
    )
    evidence_link = models.ForeignKey(
        "evidence.EvidenceLink", on_delete=models.PROTECT, related_name="verification_basis_items"
    )
    evidence_asset = models.ForeignKey(
        "evidence.EvidenceAsset", on_delete=models.PROTECT, related_name="verification_basis_items"
    )
    disposition = models.CharField(max_length=32)
    captured_at = models.DateTimeField(auto_now_add=True)

    link_created_at_snapshot = models.DateTimeField()
    link_created_by_snapshot = models.CharField(max_length=64, blank=True)
    link_target_type_snapshot = models.CharField(max_length=80)
    link_target_record_id_snapshot = models.UUIDField()
    link_target_revision_id_snapshot = models.UUIDField()
    link_purpose_snapshot = models.CharField(max_length=16)
    link_withdrawn_at_snapshot = models.DateTimeField(null=True, blank=True)
    link_withdrawn_by_snapshot = models.CharField(max_length=64, blank=True)
    link_withdrawal_reason_snapshot = models.TextField(blank=True)
    link_withdrawal_event_id_snapshot = models.UUIDField(null=True, blank=True)
    link_withdrawal_event_occurred_at_snapshot = models.DateTimeField(null=True, blank=True)
    link_withdrawal_event_recorded_at_snapshot = models.DateTimeField(null=True, blank=True)
    link_withdrawal_event_actor_snapshot = models.CharField(max_length=255, blank=True)

    asset_uploaded_at_snapshot = models.DateTimeField()
    asset_file_name_snapshot = models.CharField(max_length=255)
    asset_media_type_snapshot = models.CharField(max_length=127)
    asset_file_size_snapshot = models.PositiveBigIntegerField()
    asset_content_hash_snapshot = models.CharField(max_length=64)
    asset_storage_key_snapshot = models.CharField(max_length=512, blank=True)

    supersession_event_id_snapshot = models.UUIDField(null=True, blank=True)
    supersession_occurred_at_snapshot = models.DateTimeField(null=True, blank=True)
    supersession_recorded_at_snapshot = models.DateTimeField(null=True, blank=True)
    replacement_asset_id_snapshot = models.UUIDField(null=True, blank=True)
    replacement_content_hash_snapshot = models.CharField(max_length=64, blank=True)

    class Meta:
        ordering = ["captured_at", "verification_attempt_evidence_id"]
        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "evidence_link"],
                name="hist_verify_evidence_link_uniq",
            )
        ]
        indexes = [
            models.Index(fields=["attempt", "captured_at"], name="hist_verify_ev_time_idx")
        ]

    def clean(self):
        super().clean()
        if not self.attempt_id or not self.evidence_link_id or not self.evidence_asset_id:
            return
        link = self.evidence_link
        asset = self.evidence_asset
        if link.evidence_asset_id != asset.pk:
            raise ValidationError({
                "evidence_asset": "The selected EvidenceAsset must be the asset registered on this EvidenceLink."
            })
        if self.attempt.project_id != asset.project_id:
            raise ValidationError("VerificationAttempt, EvidenceLink and EvidenceAsset must share one project.")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("VerificationAttemptEvidence snapshots are immutable.")
        from apps.evidence.models import EvidenceSupersession, EvidenceLinkWithdrawal

        link = self.evidence_link
        asset = self.evidence_asset
        self.link_created_at_snapshot = link.created_at
        self.link_created_by_snapshot = str(link.created_by_id)
        self.link_target_type_snapshot = link.target_type
        self.link_target_record_id_snapshot = link.target_record_id
        self.link_target_revision_id_snapshot = link.target_revision_id
        self.link_purpose_snapshot = link.purpose
        self.link_withdrawn_at_snapshot = link.withdrawn_at
        self.link_withdrawn_by_snapshot = str(link.withdrawn_by_id or "")
        self.link_withdrawal_reason_snapshot = link.withdrawal_reason or ""
        withdrawal_event = EvidenceLinkWithdrawal.objects.filter(evidence_link_id=link.pk).first()
        if withdrawal_event:
            self.link_withdrawal_event_id_snapshot = withdrawal_event.event_id
            self.link_withdrawal_event_occurred_at_snapshot = withdrawal_event.occurred_at
            self.link_withdrawal_event_recorded_at_snapshot = withdrawal_event.recorded_at
            self.link_withdrawal_event_actor_snapshot = withdrawal_event.actor_display_name
        self.asset_uploaded_at_snapshot = asset.uploaded_at
        self.asset_file_name_snapshot = asset.file_name
        self.asset_media_type_snapshot = asset.media_type
        self.asset_file_size_snapshot = asset.file_size
        self.asset_content_hash_snapshot = asset.content_hash
        self.asset_storage_key_snapshot = asset.storage_object_key or ""

        supersession = EvidenceSupersession.objects.filter(
            original_asset_id=asset.pk
        ).select_related("replacement_asset").first()
        if supersession:
            self.supersession_event_id_snapshot = supersession.pk
            self.supersession_occurred_at_snapshot = supersession.occurred_at
            self.supersession_recorded_at_snapshot = supersession.recorded_at
            self.replacement_asset_id_snapshot = supersession.replacement_asset_id
            self.replacement_content_hash_snapshot = supersession.replacement_asset.content_hash

        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("VerificationAttemptEvidence snapshots cannot be deleted.")
