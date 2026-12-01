"""Immutable professional decision records and frozen evidence-basis snapshots."""
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class ReviewDecision(models.Model):
    """A recorded decision act; authority verification is explicitly not yet implemented."""

    KIND_REVIEW = "review"
    KIND_ACCEPT = "accept"
    KIND_APPROVE = "approve"
    KIND_RELEASE = "release"
    KIND_CHOICES = [
        (KIND_REVIEW, "Review"),
        (KIND_ACCEPT, "Accept"),
        (KIND_APPROVE, "Approve"),
        (KIND_RELEASE, "Release"),
    ]

    OUTCOME_ACCEPTED = "accepted"
    OUTCOME_REJECTED = "rejected"
    OUTCOME_CONDITIONAL = "conditional"
    OUTCOME_DEFERRED = "deferred"
    OUTCOME_NOTED = "noted"
    OUTCOME_CHOICES = [
        (OUTCOME_ACCEPTED, "Accepted"),
        (OUTCOME_REJECTED, "Rejected"),
        (OUTCOME_CONDITIONAL, "Conditional"),
        (OUTCOME_DEFERRED, "Deferred"),
        (OUTCOME_NOTED, "Noted"),
    ]

    decision_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    target_type = models.CharField(max_length=80)
    target_record_id = models.UUIDField()
    target_revision_id = models.UUIDField()
    decision_kind = models.CharField(max_length=16, choices=KIND_CHOICES)
    outcome = models.CharField(max_length=16, choices=OUTCOME_CHOICES)
    conditions = models.TextField(blank=True)
    comments = models.TextField(blank=True)
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="aec_review_decisions"
    )
    occurred_at = models.DateTimeField()
    recorded_at = models.DateTimeField(auto_now_add=True)
    authority_verification_status = models.CharField(
        max_length=32, default="not_implemented", editable=False
    )

    class Meta:
        ordering = ["-recorded_at", "decision_id"]
        indexes = [models.Index(fields=["project_id", "recorded_at"], name="decision_project_time_idx")]

    def clean(self):
        super().clean()
        if not (self.target_type or "").strip():
            raise ValidationError({"target_type": "An exact target type is required."})
        if not self.target_record_id or not self.target_revision_id:
            raise ValidationError("The target record and exact target revision are required.")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("ReviewDecision records are immutable; record a subsequent decision.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("ReviewDecision records cannot be deleted through the application.")


class DecisionBasisSnapshot(models.Model):
    """Frozen copy of decision context and the exact evidence items captured for it."""

    snapshot_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    decision = models.OneToOneField(
        ReviewDecision, on_delete=models.PROTECT, related_name="basis_snapshot"
    )
    captured_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="captured_decision_bases"
    )
    captured_at = models.DateTimeField()
    recorded_at = models.DateTimeField(auto_now_add=True)
    decision_snapshot = models.JSONField()
    snapshot_hash = models.CharField(max_length=64)

    class Meta:
        ordering = ["recorded_at", "snapshot_id"]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Decision-basis snapshots are immutable.")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Decision-basis snapshots cannot be deleted through the application.")


class DecisionBasisItem(models.Model):
    """One asset and optional exact link, with their states copied at capture time."""

    DISPOSITION_RELIED = "relied_upon"
    DISPOSITION_NOT_RELIED = "considered_not_relied_upon"
    DISPOSITION_CHOICES = [
        (DISPOSITION_RELIED, "Relied upon"),
        (DISPOSITION_NOT_RELIED, "Considered but not relied upon"),
    ]

    basis_item_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    snapshot = models.ForeignKey(
        DecisionBasisSnapshot, on_delete=models.PROTECT, related_name="items"
    )
    sequence = models.PositiveIntegerField()
    evidence_asset = models.ForeignKey(
        "evidence.EvidenceAsset", on_delete=models.PROTECT, related_name="decision_basis_items"
    )
    evidence_link = models.ForeignKey(
        "evidence.EvidenceLink", on_delete=models.PROTECT, null=True, blank=True,
        related_name="decision_basis_items"
    )
    disposition = models.CharField(max_length=40, choices=DISPOSITION_CHOICES)
    disposition_reason = models.TextField(blank=True)
    snapshot_data = models.JSONField()

    class Meta:
        ordering = ["sequence", "basis_item_id"]
        constraints = [
            models.UniqueConstraint(fields=["snapshot", "sequence"], name="decision_basis_sequence_uniq"),
            models.UniqueConstraint(
                fields=["snapshot", "evidence_asset", "evidence_link"],
                name="decision_basis_asset_link_uniq"
            ),
        ]

    def clean(self):
        super().clean()
        if self.disposition == self.DISPOSITION_NOT_RELIED and not (self.disposition_reason or "").strip():
            raise ValidationError({"disposition_reason": "Explain why this item was not relied upon."})
        if self.evidence_link_id and self.evidence_link.evidence_asset_id != self.evidence_asset_id:
            raise ValidationError("The selected EvidenceLink must belong to the selected EvidenceAsset.")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Decision-basis items are immutable.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Decision-basis items cannot be deleted through the application.")
