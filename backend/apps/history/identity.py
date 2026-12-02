"""C5-IMPL-01 stable identity and controlled account-binding foundation.

This module deliberately keeps person identity separate from Django authentication.
It records project-scoped, evidence-backed account bindings without treating
account possession or a mutable username as proof of a person's identity.
"""
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class IndividualIdentity(models.Model):
    individual_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    display_label = models.CharField(max_length=255)
    identity_source_reference = models.TextField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_individual_identities"
    )
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["recorded_at", "individual_id"]

    def clean(self):
        super().clean()
        if not self.display_label.strip():
            raise ValidationError({"display_label": "A stable identity display label is required."})
        if not self.identity_source_reference.strip():
            raise ValidationError({"identity_source_reference": "Record the source basis for establishing this identity record."})

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("IndividualIdentity is a stable identity record; do not rewrite it.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("IndividualIdentity records cannot be deleted through the application.")


class IdentityPolicyReference(models.Model):
    """Immutable, project-specific reference to the policy governing identity checks."""

    policy_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    policy_code = models.CharField(max_length=100)
    revision_label = models.CharField(max_length=80)
    policy_content = models.JSONField()
    source_reference = models.TextField()
    effective_from = models.DateTimeField(null=True, blank=True)
    effective_until = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_identity_policy_references"
    )
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["recorded_at", "policy_id"]
        constraints = [
            models.UniqueConstraint(
                fields=["project_id", "policy_code", "revision_label"],
                name="identity_policy_project_revision_uniq",
            )
        ]

    def clean(self):
        super().clean()
        if not self.policy_code.strip() or not self.revision_label.strip():
            raise ValidationError("An identity policy code and revision are required.")
        if not self.source_reference.strip():
            raise ValidationError({"source_reference": "An authoritative policy source reference is required."})
        if not isinstance(self.policy_content, dict):
            raise ValidationError({"policy_content": "Policy content must be a structured object."})
        if "authorised_verifiers" in self.policy_content and not isinstance(
            self.policy_content["authorised_verifiers"], list
        ):
            raise ValidationError({"policy_content": "authorised_verifiers must be a list."})
        if "required_evidence_types" in self.policy_content and not isinstance(
            self.policy_content["required_evidence_types"], list
        ):
            raise ValidationError({"policy_content": "required_evidence_types must be a list."})
        if self.effective_from and self.effective_until and self.effective_until <= self.effective_from:
            raise ValidationError({"effective_until": "Policy end must be later than its start."})

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Identity policy references are immutable; register a new revision.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Identity policy references cannot be deleted through the application.")


class IndividualAccountBinding(models.Model):
    """Project-scoped historical association between a stable person and account subject."""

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

    binding_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    individual = models.ForeignKey(
        IndividualIdentity, on_delete=models.PROTECT, related_name="account_bindings"
    )
    account_provider = models.CharField(max_length=80)
    account_subject = models.CharField(max_length=255)
    account_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True,
        related_name="individual_account_bindings",
    )
    source_reference = models.TextField()
    evidence_references = models.JSONField(default=list, blank=True)
    established_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="established_account_bindings"
    )
    occurred_at = models.DateTimeField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
    effective_from = models.DateTimeField(null=True, blank=True)
    effective_until = models.DateTimeField(null=True, blank=True)
    time_quality = models.CharField(max_length=16, choices=TIME_QUALITY_CHOICES, default=TIME_EXACT)

    class Meta:
        ordering = ["recorded_at", "binding_id"]
        indexes = [
            models.Index(fields=["project_id", "account_provider", "account_subject"], name="idbind_project_subject_idx"),
        ]

    def clean(self):
        super().clean()
        if not self.account_provider.strip() or not self.account_subject.strip():
            raise ValidationError("An immutable account provider and subject identifier are required.")
        if not self.source_reference.strip():
            raise ValidationError({"source_reference": "Record the source/provenance for this binding assertion."})
        if not isinstance(self.evidence_references, list):
            raise ValidationError({"evidence_references": "Evidence references must be a list."})
        if self.time_quality == self.TIME_UNKNOWN and self.occurred_at is not None:
            raise ValidationError({"occurred_at": "Unknown occurrence time cannot carry a precise timestamp."})
        if self.time_quality != self.TIME_UNKNOWN and self.occurred_at is None:
            raise ValidationError({"occurred_at": "Missing occurrence time must be explicitly marked unknown."})
        if self.effective_from and self.effective_until and self.effective_until <= self.effective_from:
            raise ValidationError({"effective_until": "Binding end must be later than its start."})
        if self.individual_id:
            overlaps = IndividualAccountBinding.objects.filter(
                project_id=self.project_id,
                account_provider=self.account_provider,
                account_subject=self.account_subject,
            ).exclude(pk=self.pk)
            for prior in overlaps:
                prior_start = prior.effective_from
                prior_end = prior.effective_until
                new_start = self.effective_from
                new_end = self.effective_until
                if (prior_end is None or new_start is None or new_start < prior_end) and (
                    new_end is None or prior_start is None or prior_start < new_end
                ):
                    raise ValidationError(
                        "The same project account subject has an overlapping identity-binding interval."
                    )

    @property
    def latest_recorded_status(self):
        """Most recently recorded lifecycle outcome, not an effective-at-time projection."""
        event = self.status_events.order_by("-recorded_at", "-event_id").first()
        return event.to_status if event else None

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("IndividualAccountBinding assertions are immutable; create a new binding.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("IndividualAccountBinding records cannot be deleted through the application.")


class IdentityBindingStatusEvent(models.Model):
    STATUS_PENDING = "pending"
    STATUS_VERIFIED = "verified"
    STATUS_DISPUTED = "disputed"
    STATUS_REVOKED = "revoked"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_VERIFIED, "Verified"),
        (STATUS_DISPUTED, "Disputed"),
        (STATUS_REVOKED, "Revoked"),
    ]
    ACTOR_INDIVIDUAL = "individual"
    ACTOR_SYSTEM = "system"
    ACTOR_IMPORTED = "imported"
    ACTOR_KIND_CHOICES = [
        (ACTOR_INDIVIDUAL, "Individual"),
        (ACTOR_SYSTEM, "System process"),
        (ACTOR_IMPORTED, "Imported source"),
    ]

    event_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    binding = models.ForeignKey(
        IndividualAccountBinding, on_delete=models.PROTECT, related_name="status_events"
    )
    from_status = models.CharField(max_length=16, choices=STATUS_CHOICES, null=True, blank=True)
    to_status = models.CharField(max_length=16, choices=STATUS_CHOICES)
    actor_account = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    actor_identity = models.ForeignKey(
        IndividualIdentity, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    actor_kind = models.CharField(max_length=16, choices=ACTOR_KIND_CHOICES, default=ACTOR_INDIVIDUAL)
    actor_display_name = models.CharField(max_length=255)
    reason = models.TextField()
    identity_policy = models.ForeignKey(
        IdentityPolicyReference, on_delete=models.PROTECT, null=True, blank=True,
        related_name="binding_status_events",
    )
    evidence_references = models.JSONField(default=list, blank=True)
    occurred_at = models.DateTimeField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
    effective_at = models.DateTimeField(null=True, blank=True)
    time_quality = models.CharField(
        max_length=16, choices=IndividualAccountBinding.TIME_QUALITY_CHOICES, default="exact"
    )

    class Meta:
        ordering = ["recorded_at", "event_id"]
        indexes = [
            models.Index(fields=["project_id", "occurred_at"], name="idbind_event_project_occur_idx"),
        ]

    def clean(self):
        super().clean()
        if self.binding_id and self.project_id != self.binding.project_id:
            raise ValidationError("Binding status event and account binding must share one project.")
        if self.identity_policy_id and self.identity_policy.project_id != self.project_id:
            raise ValidationError("Identity policy and binding event must share one project.")
        if not self.actor_display_name.strip() or not self.reason.strip():
            raise ValidationError("Every binding status event requires actor attribution and a reason.")
        if self.actor_kind == self.ACTOR_INDIVIDUAL and self.actor_account_id is None:
            raise ValidationError({"actor_account": "Individual event attribution requires an authenticated account."})
        if self.time_quality == IndividualAccountBinding.TIME_UNKNOWN and self.occurred_at is not None:
            raise ValidationError({"occurred_at": "Unknown occurrence time cannot carry a precise timestamp."})
        if self.time_quality != IndividualAccountBinding.TIME_UNKNOWN and self.occurred_at is None:
            raise ValidationError({"occurred_at": "Missing occurrence time must be explicitly marked unknown."})

        previous = self.binding.status_events.order_by("-recorded_at", "-event_id").first()
        if previous is None:
            if self.from_status is not None or self.to_status != self.STATUS_PENDING:
                raise ValidationError("A new binding must begin with an explicit Pending status event.")
        else:
            if self.from_status != previous.to_status:
                raise ValidationError("from_status must match the latest recorded binding status.")
            allowed = {
                self.STATUS_PENDING: {self.STATUS_VERIFIED, self.STATUS_DISPUTED, self.STATUS_REVOKED},
                self.STATUS_VERIFIED: {self.STATUS_DISPUTED, self.STATUS_REVOKED},
                self.STATUS_DISPUTED: {self.STATUS_VERIFIED, self.STATUS_REVOKED},
                self.STATUS_REVOKED: set(),
            }
            if self.to_status not in allowed[previous.to_status]:
                raise ValidationError("The requested identity-binding status transition is not permitted.")

        if self.to_status == self.STATUS_VERIFIED:
            if self.identity_policy_id is None:
                raise ValidationError("Verified binding requires an explicit project identity policy.")
            if not self.evidence_references:
                raise ValidationError("Verified binding requires supporting evidence references.")
            if any(
                not isinstance(item, dict)
                or not item.get("type")
                or not item.get("reference")
                or not item.get("provenance")
                for item in self.evidence_references
            ):
                raise ValidationError(
                    "Each verification evidence reference must preserve type, reference and provenance."
                )
            if self.actor_identity_id is None:
                raise ValidationError("Verified binding requires an attributable verifier identity.")
            content = self.identity_policy.policy_content
            authorised = content.get("authorised_verifiers", [])
            if not isinstance(authorised, list):
                raise ValidationError("The identity policy has an invalid authorised_verifiers structure.")
            authorised_pair = any(
                isinstance(item, dict)
                and str(item.get("individual_id")) == str(self.actor_identity_id)
                and str(item.get("account_user_id")) == str(self.actor_account_id)
                for item in authorised
            )
            if not authorised_pair:
                raise ValidationError(
                    "The authenticated account and verifier identity are not paired by the referenced policy."
                )
            policy_time = self.effective_at or self.occurred_at
            if self.identity_policy.effective_from and (
                policy_time is None or policy_time < self.identity_policy.effective_from
            ):
                raise ValidationError("The identity policy was not yet effective at the verification time.")
            if self.identity_policy.effective_until and (
                policy_time is None or policy_time >= self.identity_policy.effective_until
            ):
                raise ValidationError("The identity policy had expired at the verification time.")
            raw_required_types = content.get("required_evidence_types", [])
            if not isinstance(raw_required_types, list):
                raise ValidationError("The identity policy has an invalid required_evidence_types structure.")
            required_types = set(raw_required_types)
            supplied_types = {
                item.get("type") for item in self.evidence_references
                if isinstance(item, dict)
                and item.get("type")
                and item.get("reference")
                and item.get("provenance")
            }
            if not required_types or not required_types.issubset(supplied_types):
                raise ValidationError("Evidence references do not satisfy the referenced policy's declared evidence types.")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Identity-binding status events are immutable; record a new transition.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Identity-binding status events cannot be deleted through the application.")
