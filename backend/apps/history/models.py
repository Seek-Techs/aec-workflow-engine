"""Shared historical primitives and the first document/requirement domain records.

The abstract mixins standardise fields and guards only. Concrete domain tables own
their facts; this module deliberately does not introduce a generic event store.
"""
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class HistoricalAttributionMixin(models.Model):
    ACTOR_INDIVIDUAL = "individual"
    ACTOR_SYSTEM = "system"
    ACTOR_IMPORTED = "imported"
    ACTOR_KIND_CHOICES = [
        (ACTOR_INDIVIDUAL, "Individual"),
        (ACTOR_SYSTEM, "System process"),
        (ACTOR_IMPORTED, "Imported source"),
    ]
    TIME_EXACT = "exact"
    TIME_APPROXIMATE = "approximate"
    TIME_DATE_ONLY = "date_only"
    TIME_UNKNOWN = "unknown"
    TIME_QUALITY_CHOICES = [
        (TIME_EXACT, "Exact"),
        (TIME_APPROXIMATE, "Approximate"),
        (TIME_DATE_ONLY, "Date only"),
        (TIME_UNKNOWN, "Unknown"),
    ]

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name='+'
    )
    actor_kind = models.CharField(max_length=16, choices=ACTOR_KIND_CHOICES, default=ACTOR_INDIVIDUAL)
    actor_display_name = models.CharField(max_length=255, blank=True)
    actor_organisation_id = models.UUIDField(null=True, blank=True)
    occurred_at = models.DateTimeField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
    time_quality = models.CharField(max_length=16, choices=TIME_QUALITY_CHOICES, default=TIME_EXACT)
    source_reference = models.TextField(blank=True)

    class Meta:
        abstract = True

    def validate_attribution(self):
        if self.actor_kind == self.ACTOR_INDIVIDUAL and self.actor_id is None:
            raise ValidationError({"actor": "Individual attribution requires an actor account."})
        if not self.actor_display_name.strip():
            raise ValidationError({"actor_display_name": "A display/source attribution snapshot is required for every material fact."})
        if self.time_quality == self.TIME_UNKNOWN and self.occurred_at is not None:
            raise ValidationError({"occurred_at": "Unknown time quality cannot carry a precise occurrence timestamp."})
        if self.time_quality != self.TIME_UNKNOWN and self.occurred_at is None:
            raise ValidationError({"occurred_at": "A missing occurrence timestamp must be marked unknown."})


class HistoricalRevisionMixin(HistoricalAttributionMixin):
    revision_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    revision_label = models.CharField(max_length=80)
    correction_reason = models.TextField(blank=True)
    supersedes_revision_id = models.UUIDField(null=True, blank=True)

    class Meta:
        abstract = True
        ordering = ["recorded_at", "revision_id"]

    def clean(self):
        super().clean()
        if self.supersedes_revision_id:
            if self.supersedes_revision_id == self.revision_id:
                raise ValidationError({"supersedes_revision_id": "A revision cannot supersede itself."})
            prior = type(self).objects.filter(pk=self.supersedes_revision_id).first()
            if prior is None:
                raise ValidationError({"supersedes_revision_id": "The referenced predecessor revision does not exist in this domain."})
            if prior.project_id != self.project_id:
                raise ValidationError({"supersedes_revision_id": "A revision cannot supersede a revision from another project."})
            if not self.correction_reason.strip():
                raise ValidationError({"correction_reason": "A supersession/correction reason is required."})

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Historical revisions are immutable; create a new revision.")
        self.validate_attribution()
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Historical revisions cannot be deleted through the application.")


class HistoricalEventMixin(HistoricalAttributionMixin):
    event_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    reason = models.TextField(blank=True)

    class Meta:
        abstract = True
        ordering = ["occurred_at", "recorded_at", "event_id"]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Historical events are immutable; record a correction event.")
        self.validate_attribution()
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Historical events cannot be deleted through the application.")


class SourceDocument(models.Model):
    document_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    document_number = models.CharField(max_length=100)
    title = models.CharField(max_length=255)
    originator_organisation_id = models.UUIDField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["document_number", "document_id"]
        constraints = [
            models.UniqueConstraint(fields=["project_id", "document_number"], name="hist_doc_number_project_uniq")
        ]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("SourceDocument identity is stable; create a DocumentVersion.")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("SourceDocument identities cannot be deleted through the application.")


class DocumentVersion(HistoricalRevisionMixin):
    content = models.JSONField()
    source_document = models.ForeignKey(SourceDocument, on_delete=models.PROTECT, related_name="versions")
    file_asset_id = models.UUIDField(null=True, blank=True)

    class Meta(HistoricalRevisionMixin.Meta):
        abstract = False
        constraints = [
            models.UniqueConstraint(fields=["source_document", "revision_label"], name="hist_doc_revision_label_uniq")
        ]

    def clean(self):
        super().clean()
        if self.source_document_id and self.project_id != self.source_document.project_id:
            raise ValidationError("DocumentVersion and SourceDocument must share one project.")
        if self.supersedes_revision_id == self.revision_id:
            raise ValidationError("A revision cannot supersede itself.")


class DocumentVersionEvent(HistoricalEventMixin):
    EVENT_ISSUED = "issued"
    EVENT_RECEIVED = "received"
    EVENT_AUTHORISED = "authorised_for_construction"
    EVENT_AUTHORITY_REVOKED = "construction_authority_revoked"
    EVENT_WITHDRAWN = "withdrawn"
    EVENT_CHOICES = [
        (EVENT_ISSUED, "Issued"),
        (EVENT_RECEIVED, "Received by project"),
        (EVENT_AUTHORISED, "Authorised for construction"),
        (EVENT_AUTHORITY_REVOKED, "Construction authority revoked"),
        (EVENT_WITHDRAWN, "Withdrawn"),
    ]
    document_version = models.ForeignKey(DocumentVersion, on_delete=models.PROTECT, related_name="history_events")
    event_type = models.CharField(max_length=40, choices=EVENT_CHOICES)

    class Meta(HistoricalEventMixin.Meta):
        abstract = False
        indexes = [models.Index(fields=["project_id", "occurred_at"], name="hist_doc_event_occur_idx")]

    def clean(self):
        super().clean()
        if self.document_version_id and self.project_id != self.document_version.project_id:
            raise ValidationError("Document event and version must share one project.")


class Requirement(models.Model):
    requirement_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    requirement_code = models.CharField(max_length=100)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["requirement_code", "requirement_id"]
        constraints = [
            models.UniqueConstraint(fields=["project_id", "requirement_code"], name="hist_req_code_project_uniq")
        ]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Requirement identity is stable; create a RequirementRevision.")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Requirement identities cannot be deleted through the application.")


class RequirementRevision(HistoricalRevisionMixin):
    requirement = models.ForeignKey(Requirement, on_delete=models.PROTECT, related_name="revisions")
    wording = models.TextField()
    source_document_version = models.ForeignKey(
        DocumentVersion, on_delete=models.PROTECT, null=True, blank=True, related_name="derived_requirements"
    )
    source_position = models.JSONField(null=True, blank=True)
    manual_basis = models.TextField(blank=True)

    class Meta(HistoricalRevisionMixin.Meta):
        abstract = False
        constraints = [
            models.UniqueConstraint(fields=["requirement", "revision_label"], name="hist_req_revision_label_uniq")
        ]

    def clean(self):
        super().clean()
        if self.requirement_id and self.project_id != self.requirement.project_id:
            raise ValidationError("RequirementRevision and Requirement must share one project.")
        if self.source_document_version_id and self.project_id != self.source_document_version.project_id:
            raise ValidationError("Requirement source must belong to the same project.")
        if not self.source_document_version_id and not self.manual_basis.strip():
            raise ValidationError("A requirement revision needs a source document version or recorded manual basis.")


class RequirementDetermination(HistoricalEventMixin):
    TYPE_CONFIRMATION = "confirmation"
    TYPE_APPLICABILITY = "applicability"
    TYPE_CHOICES = [(TYPE_CONFIRMATION, "Confirmation"), (TYPE_APPLICABILITY, "Applicability")]
    OUTCOME_CONFIRMED = "confirmed"
    OUTCOME_REJECTED = "rejected"
    OUTCOME_APPLICABLE = "applicable"
    OUTCOME_NOT_APPLICABLE = "not_applicable"
    OUTCOME_CONDITIONAL = "conditional"
    OUTCOME_UNRESOLVED = "unresolved"
    OUTCOME_CHOICES = [
        (OUTCOME_CONFIRMED, "Confirmed"), (OUTCOME_REJECTED, "Rejected"),
        (OUTCOME_APPLICABLE, "Applicable"), (OUTCOME_NOT_APPLICABLE, "Not applicable"),
        (OUTCOME_CONDITIONAL, "Conditional"), (OUTCOME_UNRESOLVED, "Unresolved"),
    ]
    requirement_revision = models.ForeignKey(RequirementRevision, on_delete=models.PROTECT, related_name="determinations")
    determination_type = models.CharField(max_length=16, choices=TYPE_CHOICES)
    outcome = models.CharField(max_length=24, choices=OUTCOME_CHOICES)
    scope = models.JSONField(default=dict, blank=True)

    class Meta(HistoricalEventMixin.Meta):
        abstract = False
        indexes = [models.Index(fields=["project_id", "occurred_at"], name="hist_req_det_occur_idx")]

    def clean(self):
        super().clean()
        if self.requirement_revision_id and self.project_id != self.requirement_revision.project_id:
            raise ValidationError("Requirement determination must share its revision's project.")
        allowed = (
            {self.OUTCOME_CONFIRMED, self.OUTCOME_REJECTED, self.OUTCOME_UNRESOLVED}
            if self.determination_type == self.TYPE_CONFIRMATION
            else {self.OUTCOME_APPLICABLE, self.OUTCOME_NOT_APPLICABLE, self.OUTCOME_CONDITIONAL, self.OUTCOME_UNRESOLVED}
        )
        if self.outcome not in allowed:
            raise ValidationError({"outcome": "Outcome is not valid for this determination type."})
        if self.outcome in {self.OUTCOME_REJECTED, self.OUTCOME_NOT_APPLICABLE, self.OUTCOME_UNRESOLVED} and not self.reason.strip():
            raise ValidationError({"reason": "A reason is required for this determination outcome."})


class Observation(models.Model):
    """Stable identity for one project observation; content lives in immutable revisions."""
    observation_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    observation_code = models.CharField(max_length=100)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["observation_code", "observation_id"]
        constraints = [
            models.UniqueConstraint(fields=["project_id", "observation_code"], name="hist_obs_code_project_uniq")
        ]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Observation identity is stable; create an ObservationRevision.")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Observation identities cannot be deleted through the application.")


class ObservationRevision(HistoricalRevisionMixin):
    observation = models.ForeignKey(Observation, on_delete=models.PROTECT, related_name="revisions")
    description = models.TextField()
    severity = models.CharField(max_length=32, blank=True)
    location_reference = models.TextField(blank=True)
    requirement_revision = models.ForeignKey(
        RequirementRevision, on_delete=models.PROTECT, null=True, blank=True,
        related_name="observation_revisions",
    )

    class Meta(HistoricalRevisionMixin.Meta):
        abstract = False
        constraints = [
            models.UniqueConstraint(fields=["observation", "revision_label"], name="hist_obs_revision_label_uniq")
        ]

    def clean(self):
        super().clean()
        if self.observation_id and self.project_id != self.observation.project_id:
            raise ValidationError("ObservationRevision and Observation must share one project.")
        if self.requirement_revision_id and self.project_id != self.requirement_revision.project_id:
            raise ValidationError("Observation requirement revision must belong to the same project.")
        if self.supersedes_revision_id:
            predecessor = type(self).objects.filter(pk=self.supersedes_revision_id).first()
            if predecessor and predecessor.observation_id != self.observation_id:
                raise ValidationError("An ObservationRevision may supersede only a revision of the same observation.")


class ObservationStatusEvent(HistoricalEventMixin):
    STATUS_OPEN = "open"
    STATUS_UNDER_REVIEW = "under_review"
    STATUS_CONFIRMED = "confirmed"
    STATUS_DISPUTED = "disputed"
    STATUS_CLOSED = "closed"
    STATUS_REOPENED = "reopened"
    STATUS_WITHDRAWN = "withdrawn"
    STATUS_CHOICES = [
        (STATUS_OPEN, "Open"), (STATUS_UNDER_REVIEW, "Under review"),
        (STATUS_CONFIRMED, "Confirmed"), (STATUS_DISPUTED, "Disputed"),
        (STATUS_CLOSED, "Closed"), (STATUS_REOPENED, "Reopened"),
        (STATUS_WITHDRAWN, "Withdrawn"),
    ]
    observation = models.ForeignKey(Observation, on_delete=models.PROTECT, related_name="status_events")
    observation_revision = models.ForeignKey(
        ObservationRevision, on_delete=models.PROTECT, null=True, blank=True,
        related_name="status_events",
    )
    from_status = models.CharField(max_length=24, blank=True, choices=STATUS_CHOICES)
    to_status = models.CharField(max_length=24, choices=STATUS_CHOICES)

    class Meta(HistoricalEventMixin.Meta):
        abstract = False
        indexes = [models.Index(fields=["project_id", "occurred_at"], name="hist_obs_event_occur_idx")]

    def clean(self):
        super().clean()
        if self.observation_id and self.project_id != self.observation.project_id:
            raise ValidationError("Observation status event and observation must share one project.")
        if self.observation_revision_id:
            if self.observation_revision.project_id != self.project_id:
                raise ValidationError("Observation status event and revision must share one project.")
            if self.observation_revision.observation_id != self.observation_id:
                raise ValidationError("Observation status event revision must belong to its observation.")
        if self.from_status and self.from_status == self.to_status:
            raise ValidationError("A status event must record an actual status transition.")
        if self.to_status in {self.STATUS_CLOSED, self.STATUS_WITHDRAWN} and not self.reason.strip():
            raise ValidationError("Closing or withdrawing an observation requires a reason.")


class CorrectiveAction(models.Model):
    """Stable identity for an action raised against an observation."""
    action_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    observation = models.ForeignKey(Observation, on_delete=models.PROTECT, related_name="corrective_actions")
    action_code = models.CharField(max_length=100)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["action_code", "action_id"]
        constraints = [
            models.UniqueConstraint(fields=["project_id", "action_code"], name="hist_action_code_project_uniq")
        ]

    def clean(self):
        super().clean()
        if self.observation_id and self.project_id != self.observation.project_id:
            raise ValidationError("CorrectiveAction and Observation must share one project.")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("CorrectiveAction identity is stable; create a CorrectiveActionRevision.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("CorrectiveAction identities cannot be deleted through the application.")


class CorrectiveActionRevision(HistoricalRevisionMixin):
    action = models.ForeignKey(CorrectiveAction, on_delete=models.PROTECT, related_name="revisions")
    description = models.TextField()
    responsible_party_name = models.CharField(max_length=255, blank=True)
    responsible_organisation_id = models.UUIDField(null=True, blank=True)
    due_at = models.DateTimeField(null=True, blank=True)

    class Meta(HistoricalRevisionMixin.Meta):
        abstract = False
        constraints = [
            models.UniqueConstraint(fields=["action", "revision_label"], name="hist_action_revision_label_uniq")
        ]

    def clean(self):
        super().clean()
        if self.action_id and self.project_id != self.action.project_id:
            raise ValidationError("CorrectiveActionRevision and CorrectiveAction must share one project.")
        if self.supersedes_revision_id:
            predecessor = type(self).objects.filter(pk=self.supersedes_revision_id).first()
            if predecessor and predecessor.action_id != self.action_id:
                raise ValidationError("A CorrectiveActionRevision may supersede only a revision of the same action.")


class CorrectiveActionStatusEvent(HistoricalEventMixin):
    STATUS_PROPOSED = "proposed"
    STATUS_ACCEPTED = "accepted"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_SUBMITTED = "submitted_for_verification"
    STATUS_VERIFIED = "verified"
    STATUS_NOT_VERIFIED = "not_verified"
    STATUS_CLOSED = "closed"
    STATUS_CANCELLED = "cancelled"
    STATUS_REOPENED = "reopened"
    STATUS_CHOICES = [
        (STATUS_PROPOSED, "Proposed"), (STATUS_ACCEPTED, "Accepted"),
        (STATUS_IN_PROGRESS, "In progress"), (STATUS_SUBMITTED, "Submitted for verification"),
        (STATUS_VERIFIED, "Verified"), (STATUS_NOT_VERIFIED, "Not verified"),
        (STATUS_CLOSED, "Closed"), (STATUS_CANCELLED, "Cancelled"),
        (STATUS_REOPENED, "Reopened"),
    ]
    action = models.ForeignKey(CorrectiveAction, on_delete=models.PROTECT, related_name="status_events")
    action_revision = models.ForeignKey(
        CorrectiveActionRevision, on_delete=models.PROTECT, null=True, blank=True,
        related_name="status_events",
    )
    from_status = models.CharField(max_length=32, blank=True, choices=STATUS_CHOICES)
    to_status = models.CharField(max_length=32, choices=STATUS_CHOICES)

    class Meta(HistoricalEventMixin.Meta):
        abstract = False
        indexes = [models.Index(fields=["project_id", "occurred_at"], name="hist_action_event_occur_idx")]

    def clean(self):
        super().clean()
        if self.action_id and self.project_id != self.action.project_id:
            raise ValidationError("Corrective action status event and action must share one project.")
        if self.action_revision_id:
            if self.action_revision.project_id != self.project_id:
                raise ValidationError("Corrective action status event and revision must share one project.")
            if self.action_revision.action_id != self.action_id:
                raise ValidationError("Corrective action status event revision must belong to its action.")
        if self.from_status and self.from_status == self.to_status:
            raise ValidationError("A status event must record an actual status transition.")
        if self.to_status in {self.STATUS_CLOSED, self.STATUS_CANCELLED} and not self.reason.strip():
            raise ValidationError("Closing or cancelling a corrective action requires a reason.")


class ContractorSubmission(models.Model):
    """Stable identity for a continuing contractor submission subject."""
    submission_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    submission_reference = models.CharField(max_length=100)
    title = models.CharField(max_length=255)
    work_package_reference = models.CharField(max_length=255, blank=True)
    contractor_organisation_id = models.UUIDField(null=True, blank=True)
    contractor_name_snapshot = models.CharField(max_length=255, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["submission_reference", "submission_id"]
        constraints = [
            models.UniqueConstraint(fields=["project_id", "submission_reference"], name="hist_sub_ref_project_uniq")
        ]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("ContractorSubmission identity is stable; create a SubmissionVersion.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("ContractorSubmission identities cannot be deleted through the application.")


class SubmissionVersion(HistoricalRevisionMixin):
    """One immutable formal submission or resubmission under a stable submission identity."""
    submission = models.ForeignKey(ContractorSubmission, on_delete=models.PROTECT, related_name="versions")
    content = models.JSONField(default=dict, blank=True)
    file_asset_id = models.UUIDField(null=True, blank=True)
    contractor_organisation_id = models.UUIDField(null=True, blank=True)
    contractor_name_snapshot = models.CharField(max_length=255, blank=True)

    class Meta(HistoricalRevisionMixin.Meta):
        abstract = False
        constraints = [
            models.UniqueConstraint(fields=["submission", "revision_label"], name="hist_sub_version_label_uniq")
        ]

    def clean(self):
        super().clean()
        if self.submission_id and self.project_id != self.submission.project_id:
            raise ValidationError("SubmissionVersion and ContractorSubmission must share one project.")
        if not self.file_asset_id and not self.content:
            raise ValidationError("A SubmissionVersion must preserve content metadata or reference a registered file asset.")
        if self.file_asset_id:
            # Import locally: apps.evidence.models imports the shared history mixins.
            from apps.evidence.models import EvidenceAsset
            asset = EvidenceAsset.objects.filter(pk=self.file_asset_id).first()
            if asset is None:
                raise ValidationError({"file_asset_id": "The referenced submission file is not a registered EvidenceAsset."})
            if asset.project_id != self.project_id:
                raise ValidationError({"file_asset_id": "Submission file asset and SubmissionVersion must share one project."})
        if self.supersedes_revision_id:
            predecessor = type(self).objects.filter(pk=self.supersedes_revision_id).first()
            if predecessor and predecessor.submission_id != self.submission_id:
                raise ValidationError("A SubmissionVersion may supersede only a version of the same submission.")


class ReviewComment(models.Model):
    """Stable identity for a reviewer comment against an exact submitted version."""
    comment_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    submission_version = models.ForeignKey(SubmissionVersion, on_delete=models.PROTECT, related_name="review_comments")
    comment_reference = models.CharField(max_length=100)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["comment_reference", "comment_id"]
        constraints = [
            models.UniqueConstraint(fields=["project_id", "comment_reference"], name="hist_comment_ref_project_uniq")
        ]

    def clean(self):
        super().clean()
        if self.submission_version_id and self.project_id != self.submission_version.project_id:
            raise ValidationError("ReviewComment and its SubmissionVersion must share one project.")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("ReviewComment identity is stable; create a ReviewCommentRevision.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("ReviewComment identities cannot be deleted through the application.")


class ReviewCommentRevision(HistoricalRevisionMixin):
    """Immutable wording and subject/location examined for one review comment."""
    comment = models.ForeignKey(ReviewComment, on_delete=models.PROTECT, related_name="revisions")
    comment_text = models.TextField()
    subject_reference = models.TextField()
    severity = models.CharField(max_length=32, blank=True)
    category = models.CharField(max_length=64, blank=True)

    class Meta(HistoricalRevisionMixin.Meta):
        abstract = False
        constraints = [
            models.UniqueConstraint(fields=["comment", "revision_label"], name="hist_comment_revision_label_uniq")
        ]

    def clean(self):
        super().clean()
        if self.comment_id and self.project_id != self.comment.project_id:
            raise ValidationError("ReviewCommentRevision and ReviewComment must share one project.")
        if self.supersedes_revision_id:
            predecessor = type(self).objects.filter(pk=self.supersedes_revision_id).first()
            if predecessor and predecessor.comment_id != self.comment_id:
                raise ValidationError("A ReviewCommentRevision may supersede only a revision of the same comment.")


class ReviewCommentStatusEvent(HistoricalEventMixin):
    STATUS_OPEN = "open"
    STATUS_RESPONSE_RECEIVED = "response_received"
    STATUS_UNDER_REVIEW = "under_review"
    STATUS_ACCEPTED = "accepted"
    STATUS_NOT_ACCEPTED = "not_accepted"
    STATUS_CLOSED = "closed"
    STATUS_REOPENED = "reopened"
    STATUS_WITHDRAWN = "withdrawn"
    STATUS_CHOICES = [
        (STATUS_OPEN, "Open"), (STATUS_RESPONSE_RECEIVED, "Response received"),
        (STATUS_UNDER_REVIEW, "Under review"), (STATUS_ACCEPTED, "Accepted"),
        (STATUS_NOT_ACCEPTED, "Not accepted"), (STATUS_CLOSED, "Closed"),
        (STATUS_REOPENED, "Reopened"), (STATUS_WITHDRAWN, "Withdrawn"),
    ]
    comment = models.ForeignKey(ReviewComment, on_delete=models.PROTECT, related_name="status_events")
    comment_revision = models.ForeignKey(
        ReviewCommentRevision, on_delete=models.PROTECT, null=True, blank=True, related_name="status_events"
    )
    from_status = models.CharField(max_length=24, blank=True, choices=STATUS_CHOICES)
    to_status = models.CharField(max_length=24, choices=STATUS_CHOICES)

    class Meta(HistoricalEventMixin.Meta):
        abstract = False
        indexes = [models.Index(fields=["project_id", "occurred_at"], name="hist_comment_event_occur_idx")]

    def clean(self):
        super().clean()
        if self.comment_id and self.project_id != self.comment.project_id:
            raise ValidationError("Review comment status event and comment must share one project.")
        if self.comment_revision_id:
            if self.comment_revision.project_id != self.project_id:
                raise ValidationError("Review comment status event and revision must share one project.")
            if self.comment_revision.comment_id != self.comment_id:
                raise ValidationError("Review comment status event revision must belong to its comment.")
        if self.from_status and self.from_status == self.to_status:
            raise ValidationError("A status event must record an actual status transition.")
        if self.to_status in {self.STATUS_CLOSED, self.STATUS_WITHDRAWN} and not self.reason.strip():
            raise ValidationError("Closing or withdrawing a review comment requires a reason.")


class ContractorResponse(HistoricalEventMixin):
    """One immutable contractor response occurrence; repeated responses are separate rows."""
    comment = models.ForeignKey(ReviewComment, on_delete=models.PROTECT, related_name="contractor_responses")
    submission_version = models.ForeignKey(
        SubmissionVersion, on_delete=models.PROTECT, null=True, blank=True, related_name="contractor_responses"
    )
    response_text = models.TextField()
    contractor_organisation_id = models.UUIDField(null=True, blank=True)
    contractor_name_snapshot = models.CharField(max_length=255, blank=True)
    supersedes_response = models.ForeignKey(
        "self", on_delete=models.PROTECT, null=True, blank=True, related_name="superseding_responses"
    )
    correction_reason = models.TextField(blank=True)

    class Meta(HistoricalEventMixin.Meta):
        abstract = False
        indexes = [models.Index(fields=["project_id", "occurred_at"], name="hist_response_occur_idx")]

    def clean(self):
        super().clean()
        if self.comment_id and self.project_id != self.comment.project_id:
            raise ValidationError("ContractorResponse and ReviewComment must share one project.")
        if self.submission_version_id:
            if self.submission_version.project_id != self.project_id:
                raise ValidationError("ContractorResponse and SubmissionVersion must share one project.")
            if self.submission_version.submission_id != self.comment.submission_version.submission_id:
                raise ValidationError("ContractorResponse version must belong to the submission reviewed by this comment.")
        if self.supersedes_response_id:
            if self.supersedes_response.project_id != self.project_id:
                raise ValidationError("A response cannot supersede a response from another project.")
            if self.supersedes_response.comment_id != self.comment_id:
                raise ValidationError("A response may supersede only a response to the same review comment.")
            if not self.correction_reason.strip():
                raise ValidationError("A response correction/supersession requires a reason.")



class SubmissionVersionEvent(HistoricalEventMixin):
    """Project-side lifecycle facts for a submitted version, distinct from contractor submission time."""
    EVENT_RECEIVED = "received_by_project"
    EVENT_RETURNED = "returned_for_revision"
    EVENT_ACCEPTED = "accepted_for_review"
    EVENT_WITHDRAWN = "withdrawn"
    EVENT_CHOICES = [
        (EVENT_RECEIVED, "Received by project"),
        (EVENT_RETURNED, "Returned for revision"),
        (EVENT_ACCEPTED, "Accepted for review"),
        (EVENT_WITHDRAWN, "Withdrawn"),
    ]
    submission_version = models.ForeignKey(
        SubmissionVersion, on_delete=models.PROTECT, related_name="lifecycle_events"
    )
    event_type = models.CharField(max_length=32, choices=EVENT_CHOICES)

    class Meta(HistoricalEventMixin.Meta):
        abstract = False
        indexes = [
            models.Index(fields=["project_id", "occurred_at"], name="hist_sub_event_occur_idx")
        ]

    def clean(self):
        super().clean()
        if self.submission_version_id and self.project_id != self.submission_version.project_id:
            raise ValidationError("SubmissionVersionEvent and SubmissionVersion must share one project.")
        if self.event_type in {self.EVENT_RETURNED, self.EVENT_WITHDRAWN} and not self.reason.strip():
            raise ValidationError("Returning or withdrawing a submission version requires a reason.")



class VerificationAttempt(HistoricalEventMixin):
    """One immutable verification attempt against a corrective action.

    A failed attempt is never updated when a later attempt succeeds. Evidence basis
    is a frozen list of evidence-link/asset identifiers and dispositions captured
    for this attempt; it is not a live query of current links.
    """
    OUTCOME_VERIFIED = "verified"
    OUTCOME_NOT_VERIFIED = "not_verified"
    OUTCOME_PARTIALLY_VERIFIED = "partially_verified"
    OUTCOME_INCONCLUSIVE = "inconclusive"
    OUTCOME_CANCELLED = "cancelled"
    OUTCOME_CHOICES = [
        (OUTCOME_VERIFIED, "Verified"),
        (OUTCOME_NOT_VERIFIED, "Not verified"),
        (OUTCOME_PARTIALLY_VERIFIED, "Partially verified"),
        (OUTCOME_INCONCLUSIVE, "Inconclusive"),
        (OUTCOME_CANCELLED, "Cancelled"),
    ]

    action = models.ForeignKey(
        CorrectiveAction, on_delete=models.PROTECT, related_name="verification_attempts"
    )
    action_revision = models.ForeignKey(
        CorrectiveActionRevision, on_delete=models.PROTECT, null=True, blank=True,
        related_name="verification_attempts",
    )
    attempt_number = models.PositiveIntegerField()
    outcome = models.CharField(max_length=24, choices=OUTCOME_CHOICES)
    findings = models.TextField(blank=True)
    evidence_basis = models.JSONField(default=list, blank=True)

    class Meta(HistoricalEventMixin.Meta):
        abstract = False
        constraints = [
            models.UniqueConstraint(
                fields=["action", "attempt_number"],
                name="hist_verify_attempt_number_uniq",
            ),
            models.CheckConstraint(
                condition=models.Q(attempt_number__gte=1),
                name="hist_verify_attempt_number_positive",
            ),
        ]
        indexes = [
            models.Index(fields=["project_id", "occurred_at"], name="hist_verify_occur_idx"),
            models.Index(fields=["action", "attempt_number"], name="hist_verify_action_num_idx"),
        ]

    def save(self, *args, **kwargs):
        from django.db import transaction
        from apps.evidence.models import EvidenceLink, EvidenceAsset
        is_new = self._state.adding
        with transaction.atomic():
            super().save(*args, **kwargs)
            if is_new:
                from .verification import VerificationAttemptEvidence
                for item in self.evidence_basis:
                    link = EvidenceLink.objects.get(pk=item["evidence_link_id"])
                    asset = EvidenceAsset.objects.get(pk=item["asset_id"])
                    VerificationAttemptEvidence.objects.create(
                        attempt=self, evidence_link=link, evidence_asset=asset,
                        disposition=item["disposition"],
                    )

    def clean(self):
        super().clean()
        if self.action_id and self.project_id != self.action.project_id:
            raise ValidationError("VerificationAttempt and CorrectiveAction must share one project.")
        if self.action_revision_id:
            if self.action_revision.project_id != self.project_id:
                raise ValidationError("VerificationAttempt and action revision must share one project.")
            if self.action_revision.action_id != self.action_id:
                raise ValidationError("VerificationAttempt revision must belong to its corrective action.")
        if self.outcome == self.OUTCOME_VERIFIED and not self.findings.strip():
            raise ValidationError({"findings": "A verified attempt must record its verification findings."})
        if self.outcome in {self.OUTCOME_NOT_VERIFIED, self.OUTCOME_PARTIALLY_VERIFIED,
                            self.OUTCOME_INCONCLUSIVE, self.OUTCOME_CANCELLED} and not self.reason.strip():
            raise ValidationError({"reason": "A reason is required for an unsuccessful, partial, inconclusive or cancelled attempt."})
        if not isinstance(self.evidence_basis, list):
            raise ValidationError({"evidence_basis": "Evidence basis must be a list of frozen evidence references."})
        from apps.evidence.models import EvidenceLink, EvidenceAsset
        seen_links = set()
        for item in self.evidence_basis:
            if not isinstance(item, dict) or not item.get("evidence_link_id") or not item.get("asset_id") or not item.get("disposition"):
                raise ValidationError({
                    "evidence_basis": "Each evidence basis item requires registered evidence_link_id, asset_id and disposition."
                })
            if item["evidence_link_id"] in seen_links:
                raise ValidationError({"evidence_basis": "An EvidenceLink may appear only once in one verification attempt."})
            seen_links.add(item["evidence_link_id"])
            try:
                link = EvidenceLink.objects.select_related("evidence_asset").get(pk=item["evidence_link_id"])
                asset = EvidenceAsset.objects.get(pk=item["asset_id"])
            except (EvidenceLink.DoesNotExist, EvidenceAsset.DoesNotExist, ValueError, TypeError):
                raise ValidationError({"evidence_basis": "Every evidence reference must resolve to a registered EvidenceLink and EvidenceAsset."})
            if link.evidence_asset_id != asset.pk:
                raise ValidationError({"evidence_basis": "The referenced EvidenceAsset must be the asset registered on the EvidenceLink."})
            if asset.project_id != self.project_id:
                raise ValidationError({"evidence_basis": "VerificationAttempt and referenced evidence must share one project."})


# Import the related model after VerificationAttempt is defined to avoid a circular import.
from .verification import VerificationAttemptEvidence  # noqa: E402


# C5-IMPL-01 identity records are defined separately to keep the historical
# domain module readable; import them here so Django registers them normally.
from .identity import (  # noqa: E402,F401
    IdentityBindingStatusEvent,
    IdentityTrustBootstrap,
    IdentityPolicyRegistrationEvent,
    IdentityPolicyReference,
    IndividualAccountBinding,
    IndividualIdentity,
)


# C5-IMPL-02 membership and role-occupancy history.
from .membership import (  # noqa: E402,F401
    ProjectMembership,
    ProjectMembershipEvent,
    RoleOccupancy,
    RoleOccupancyEvent,
)


# C5-IMPL-03 WP01/WP02 grant representation.
from .grants import (  # noqa: E402,F401
    ApprovalAuthority, ApprovalAuthorityHolderBasis, ApprovalAuthorityRevision, ScopeSchemaVersion,
    ApprovalAuthorityScope, UnresolvedScopeAssertion, UnresolvedScopeAssertionResolution,
    ApprovalAuthorityScopeSourceMapping, ApprovalAuthorityScopeSourceMappingCorrection,
)
