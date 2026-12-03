"""C5-IMPL-01 stable identity and controlled account-binding foundation.

This module deliberately keeps person identity separate from Django authentication.
It records project-scoped, evidence-backed account bindings without treating
account possession or a mutable username as proof of a person's identity.
"""
import uuid
import hashlib
import json

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction, connection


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
    REGISTRATION_PENDING = "pending"
    REGISTRATION_APPROVED = "approved"
    REGISTRATION_DISPUTED = "disputed"
    REGISTRATION_WITHDRAWN = "withdrawn"
    REGISTRATION_CHOICES = [
        (REGISTRATION_PENDING, "Pending"),
        (REGISTRATION_APPROVED, "Approved"),
        (REGISTRATION_DISPUTED, "Disputed"),
        (REGISTRATION_WITHDRAWN, "Withdrawn"),
    ]
    REGISTRATION_ORIGIN_CONTROLLED = "controlled_event"
    REGISTRATION_ORIGIN_IMPORTED = "imported_historical"
    REGISTRATION_ORIGIN_CHOICES = [
        (REGISTRATION_ORIGIN_CONTROLLED, "Controlled application event"),
        (REGISTRATION_ORIGIN_IMPORTED, "Imported historical approval"),
    ]
    registration_status = models.CharField(max_length=16, choices=REGISTRATION_CHOICES, default=REGISTRATION_PENDING)
    registration_origin = models.CharField(
        max_length=32, choices=REGISTRATION_ORIGIN_CHOICES, default=REGISTRATION_ORIGIN_CONTROLLED
    )
    registration_import_provenance = models.TextField(blank=True)
    registration_import_complete = models.BooleanField(default=False)
    registration_authority_reference = models.TextField(blank=True)
    registration_approval_reference = models.TextField(blank=True)
    registration_evidence_references = models.JSONField(default=list, blank=True)
    registration_approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True,
        related_name="approved_identity_policy_registrations",
    )
    registration_approved_by_identity = models.ForeignKey(
        "history.IndividualIdentity", on_delete=models.PROTECT, null=True, blank=True,
        related_name="approved_identity_policy_registrations",
    )
    registration_approved_at = models.DateTimeField(null=True, blank=True)
    policy_content_sha256 = models.CharField(max_length=64, blank=True)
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
        if not isinstance(self.registration_evidence_references, list):
            raise ValidationError({"registration_evidence_references": "Registration evidence must be a list."})
        if self.registration_status == self.REGISTRATION_APPROVED:
            if self.registration_origin != self.REGISTRATION_ORIGIN_IMPORTED:
                raise ValidationError(
                    "An initially approved policy must be explicitly designated as an imported historical approval; "
                    "new approvals must use the controlled registration-event path."
                )
            if not self.registration_import_provenance.strip():
                raise ValidationError("Imported historical policy approval requires import provenance.")
            if self.registration_import_complete:
                required = [
                    self.registration_authority_reference,
                    self.registration_approval_reference,
                ]
                if not all(value and value.strip() for value in required):
                    raise ValidationError("A complete imported approval requires authority and approval references.")
                if not self.registration_evidence_references or not all(
                    isinstance(item, dict) and item.get("reference") and item.get("provenance")
                    for item in self.registration_evidence_references
                ):
                    raise ValidationError("A complete imported approval requires provenance-backed supporting evidence.")
                if not self.registration_approved_by_id or not self.registration_approved_by_identity_id:
                    raise ValidationError("A complete imported approval requires an attributable approving account and individual.")
                if self.registration_approved_by_id == self.created_by_id:
                    raise ValidationError("The policy importer cannot be recorded as the approving actor.")
                if self.registration_approved_at is None:
                    raise ValidationError("A complete imported approval requires its source occurrence time.")
                approver_bindings = IndividualAccountBinding.objects.filter(
                    project_id=self.project_id,
                    account_user_id=self.registration_approved_by_id,
                    individual_id=self.registration_approved_by_identity_id,
                )
                if not any(
                    binding.latest_recorded_status == IndividualAccountBindingStatus.VERIFIED
                    and (latest := binding.status_events.order_by("-event_sequence").first()) is not None
                    and latest.occurred_at is not None
                    and latest.occurred_at <= self.registration_approved_at
                    and (binding.effective_from is None or self.registration_approved_at >= binding.effective_from)
                    and (binding.effective_until is None or self.registration_approved_at <= binding.effective_until)
                    for binding in approver_bindings
                ):
                    raise ValidationError("Imported approver must have an applicable Verified project account binding.")
        digest = hashlib.sha256(
            json.dumps(self.policy_content, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        if self.policy_content_sha256 and self.policy_content_sha256 != digest:
            raise ValidationError({"policy_content_sha256": "Policy content digest does not match canonical content."})

    @property
    def current_registration_status(self):
        event = self.registration_events.order_by("-event_sequence").first()
        if event:
            return event.to_status
        if self.registration_status == self.REGISTRATION_APPROVED:
            if self.registration_origin != self.REGISTRATION_ORIGIN_IMPORTED:
                return "unverified_legacy"
            if not self.registration_import_complete:
                return "incomplete_import"
        return self.registration_status

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Identity policy references are immutable; register a new revision.")
        self.policy_content_sha256 = hashlib.sha256(
            json.dumps(self.policy_content, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        ).hexdigest()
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
                # Without an explicit source boundary interpretation, touching
                # effective endpoints are treated conservatively as overlapping.
                if (prior_end is None or new_start is None or new_start <= prior_end) and (
                    new_end is None or prior_start is None or prior_start <= new_end
                ):
                    raise ValidationError(
                        "The same project account subject has an overlapping identity-binding interval."
                    )

    @property
    def latest_recorded_status(self):
        """Most recently sequenced lifecycle outcome, not an effective-at-time projection."""
        event = self.status_events.order_by("-event_sequence").first()
        return event.to_status if event else None

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("IndividualAccountBinding assertions are immutable; create a new binding.")
        # Serialise all application-level binding creations before checking intervals.
        # PostgreSQL table locking closes the check-then-insert race for every model.save path.
        with transaction.atomic():
            if connection.vendor == "postgresql":
                with connection.cursor() as cursor:
                    cursor.execute('LOCK TABLE "history_individualaccountbinding" IN SHARE ROW EXCLUSIVE MODE')
            self.full_clean()
            return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("IndividualAccountBinding records cannot be deleted through the application.")


class IdentityPolicyRegistrationEvent(models.Model):
    STATUS_APPROVED = "approved"
    STATUS_DISPUTED = "disputed"
    STATUS_WITHDRAWN = "withdrawn"
    STATUS_CHOICES = [
        (STATUS_APPROVED, "Approved"),
        (STATUS_DISPUTED, "Disputed"),
        (STATUS_WITHDRAWN, "Withdrawn"),
    ]

    registration_event_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    policy = models.ForeignKey(
        IdentityPolicyReference, on_delete=models.PROTECT, related_name="registration_events"
    )
    event_sequence = models.PositiveIntegerField(default=0, editable=False)
    from_status = models.CharField(max_length=16, blank=True)
    to_status = models.CharField(max_length=16, choices=STATUS_CHOICES)
    actor_account = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    actor_identity = models.ForeignKey(
        IndividualIdentity, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    authority_reference = models.TextField(blank=True)
    approval_reference = models.TextField(blank=True)
    evidence_references = models.JSONField(default=list, blank=True)
    reason = models.TextField()
    occurred_at = models.DateTimeField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["policy_id", "event_sequence"]
        constraints = [
            models.UniqueConstraint(fields=["policy", "event_sequence"], name="identity_policy_event_seq_uniq"),
        ]

    def clean(self):
        super().clean()
        previous = self.policy.registration_events.order_by("-event_sequence").first()
        previous_status = previous.to_status if previous else self.policy.registration_status
        if self.from_status != previous_status:
            raise ValidationError("Policy registration event must identify the latest prior registration status.")
        allowed = {
            IdentityPolicyReference.REGISTRATION_PENDING: {
                self.STATUS_APPROVED, self.STATUS_DISPUTED, self.STATUS_WITHDRAWN
            },
            IdentityPolicyReference.REGISTRATION_APPROVED: {
                self.STATUS_DISPUTED, self.STATUS_WITHDRAWN
            },
            IdentityPolicyReference.REGISTRATION_DISPUTED: {
                self.STATUS_APPROVED, self.STATUS_WITHDRAWN
            },
            IdentityPolicyReference.REGISTRATION_WITHDRAWN: set(),
        }
        if self.to_status not in allowed.get(previous_status, set()):
            raise ValidationError("The requested policy registration transition is not permitted.")
        if not self.reason.strip() or self.actor_account_id is None:
            raise ValidationError("Policy registration events require an accountable actor and reason.")
        if not isinstance(self.evidence_references, list):
            raise ValidationError("Policy registration evidence must be a list.")
        if self.to_status == self.STATUS_APPROVED:
            if self.actor_account_id == self.policy.created_by_id:
                raise ValidationError("The policy creator cannot approve their own policy through a registration event.")
            if not self.actor_identity_id or not self.authority_reference.strip() or not self.approval_reference.strip():
                raise ValidationError("Policy approval requires an attributable individual and authority/approval references.")
            if not self.evidence_references or not all(
                isinstance(item, dict) and item.get("reference") and item.get("provenance")
                for item in self.evidence_references
            ):
                raise ValidationError("Policy approval requires provenance-backed evidence references.")
            bindings = IndividualAccountBinding.objects.filter(
                project_id=self.policy.project_id,
                account_user_id=self.actor_account_id,
                individual_id=self.actor_identity_id,
            )
            if not any(
                binding.latest_recorded_status == IndividualAccountBindingStatus.VERIFIED
                and (latest := binding.status_events.order_by("-event_sequence").first()) is not None
                and latest.occurred_at is not None
                and self.occurred_at is not None
                and latest.occurred_at <= self.occurred_at
                and (binding.effective_from is None or self.occurred_at >= binding.effective_from)
                and (binding.effective_until is None or self.occurred_at <= binding.effective_until)
                for binding in bindings
            ):
                raise ValidationError("Policy approver must have an applicable Verified project account binding.")
        elif self.actor_identity_id is not None:
            if self.occurred_at is None:
                raise ValidationError("An individual policy-event actor requires an explicit occurrence time.")
            bindings = IndividualAccountBinding.objects.filter(
                project_id=self.policy.project_id,
                account_user_id=self.actor_account_id,
                individual_id=self.actor_identity_id,
            )
            applicable = False
            for binding in bindings:
                latest = binding.status_events.order_by("-event_sequence").first()
                if (
                    binding.latest_recorded_status == IndividualAccountBindingStatus.VERIFIED
                    and latest is not None
                    and latest.to_status == IdentityBindingStatusEvent.STATUS_VERIFIED
                    and latest.occurred_at is not None
                    and latest.occurred_at <= self.occurred_at
                    and (binding.effective_from is None or self.occurred_at >= binding.effective_from)
                    and (binding.effective_until is None or self.occurred_at <= binding.effective_until)
                ):
                    applicable = True
                    break
            if not applicable:
                raise ValidationError(
                    "Policy lifecycle actor requires a Verified project account binding applicable at event occurrence time."
                )

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Policy registration events are immutable; append a new event.")
        with transaction.atomic():
            locked = IdentityPolicyReference.objects.select_for_update().get(pk=self.policy_id)
            latest = locked.registration_events.order_by("-event_sequence").first()
            self.event_sequence = (latest.event_sequence + 1) if latest else 1
            self.full_clean()
            return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Policy registration events cannot be deleted through the application.")


class IndividualAccountBindingStatus:
    VERIFIED = "verified"




class IdentityTrustBootstrap(models.Model):
    """One externally evidenced, project-scoped establishment of the initial trust root."""

    bootstrap_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    bootstrap_identity = models.ForeignKey(
        IndividualIdentity, on_delete=models.PROTECT, related_name="trust_bootstrap_records"
    )
    binding = models.OneToOneField(
        IndividualAccountBinding, on_delete=models.PROTECT, related_name="trust_bootstrap_record"
    )
    account_provider = models.CharField(max_length=80)
    account_subject = models.CharField(max_length=255)
    bootstrap_actor_account = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="performed_identity_trust_bootstraps"
    )
    bootstrap_actor_identity = models.ForeignKey(
        IndividualIdentity, on_delete=models.PROTECT, null=True, blank=True,
        related_name="performed_identity_trust_bootstraps",
    )
    bootstrap_actor_provider = models.CharField(max_length=80)
    bootstrap_actor_subject = models.CharField(max_length=255)
    authority_basis_reference = models.TextField()
    bootstrap_provenance_reference = models.TextField()
    evidence_basis = models.JSONField()
    occurred_at = models.DateTimeField()
    recorded_at = models.DateTimeField(auto_now_add=True)
    effective_from = models.DateTimeField(null=True, blank=True)
    effective_until = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["recorded_at", "bootstrap_id"]
        constraints = [
            models.UniqueConstraint(fields=["project_id"], name="identity_trust_bootstrap_project_uniq"),
        ]

    def clean(self):
        super().clean()
        creating = self._state.adding
        binding = self.binding if self.binding_id else None
        if binding:
            if binding.project_id != self.project_id:
                raise ValidationError("Trust bootstrap and account binding must share one project.")
            if binding.individual_id != self.bootstrap_identity_id:
                raise ValidationError("Trust bootstrap identity must match the bound individual.")
            if binding.account_provider != self.account_provider or binding.account_subject != self.account_subject:
                raise ValidationError("Trust bootstrap must preserve the exact immutable account provider and subject.")
            if binding.account_user_id is None:
                raise ValidationError("The initial trusted account must be linked to its authenticated account.")
        if not self.authority_basis_reference.strip() or not self.bootstrap_provenance_reference.strip():
            raise ValidationError("Trust bootstrap requires an external authority basis and provenance reference.")
        if not self.account_provider.strip() or not self.account_subject.strip():
            raise ValidationError("Trust bootstrap requires the initial immutable account provider and subject.")
        if not self.bootstrap_actor_provider.strip() or not self.bootstrap_actor_subject.strip():
            raise ValidationError("Trust bootstrap must preserve the bootstrap actor's immutable account issuer and subject.")
        if self.bootstrap_actor_account_id is None:
            raise ValidationError("Trust bootstrap requires an attributable authenticated bootstrap actor.")
        if binding and self.bootstrap_actor_account_id == binding.account_user_id:
            raise ValidationError("The bootstrap actor cannot attest their own account as the initial trust root.")
        # The one-time bootstrap is permitted only before any project binding is
        # Verified. It therefore cannot use a project-Verified actor identity as
        # evidence for the bootstrap actor. Preserve the exact provider/subject
        # and external actor evidence, but classify the actor as account-only.
        if self.bootstrap_actor_identity_id is not None:
            raise ValidationError(
                "The initial bootstrap actor must remain account-only; no project-Verified individual binding "
                "can exist before the one-time trust root is established."
            )
        if not isinstance(self.evidence_basis, list):
            raise ValidationError("Trust-bootstrap evidence basis must be a list.")
        required_types = {
            "target_identity_evidence",
            "account_control_evidence",
            "authority_instrument",
            "bootstrap_actor_account_evidence",
            "bootstrap_actor_authorisation",
        }
        supplied_types = {
            item.get("type") for item in self.evidence_basis
            if isinstance(item, dict) and item.get("type") and item.get("reference") and item.get("provenance")
        }
        if not required_types.issubset(supplied_types):
            raise ValidationError(
                "Trust bootstrap requires target identity, target account control, authority instrument, bootstrap actor account and actor authorisation evidence."
            )
        if self.effective_from and self.effective_until and self.effective_until <= self.effective_from:
            raise ValidationError("Trust-bootstrap effective end must be later than its start.")
        if self.occurred_at is None:
            raise ValidationError("Trust bootstrap requires an explicit occurrence time.")

        # Creation-time controls must not invalidate this immutable record later.
        if creating:
            manifests = getattr(settings, "AEC_TRUST_BOOTSTRAP_MANIFESTS", {})
            manifest = manifests.get(str(self.project_id)) if isinstance(manifests, dict) else None
            if not isinstance(manifest, dict):
                raise ValidationError("No deployment-authorised trust-bootstrap manifest is configured for this project.")
            expected = {
                "bootstrap_actor_account_id": str(self.bootstrap_actor_account_id),
                "target_account_user_id": str(binding.account_user_id),
                "bootstrap_actor_provider": self.bootstrap_actor_provider,
                "bootstrap_actor_subject": self.bootstrap_actor_subject,
                "account_provider": self.account_provider,
                "account_subject": self.account_subject,
                "authority_basis_reference": self.authority_basis_reference,
                "bootstrap_provenance_reference": self.bootstrap_provenance_reference,
                "identity_source_reference": self.bootstrap_identity.identity_source_reference,
            }
            if any(manifest.get(key) != value for key, value in expected.items()):
                raise ValidationError("Trust-bootstrap details do not match the pre-authorised deployment manifest.")
            if binding.latest_recorded_status != IdentityBindingStatusEvent.STATUS_PENDING:
                raise ValidationError("Trust bootstrap must start from a newly Pending account binding.")
            if IdentityTrustBootstrap.objects.filter(project_id=self.project_id).exists():
                raise ValidationError("A project may have only one initial trust-bootstrap record.")
            if IndividualAccountBinding.objects.filter(
                project_id=self.project_id,
                status_events__to_status=IdentityBindingStatusEvent.STATUS_VERIFIED,
            ).exclude(pk=self.binding_id).exists():
                raise ValidationError("A trust bootstrap cannot create a second root after a project binding is already Verified.")
    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Trust-bootstrap records are immutable; corrections require a separate governed record.")
        with transaction.atomic():
            if connection.vendor == "postgresql":
                with connection.cursor() as cursor:
                    cursor.execute(
                        "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                        [str(self.project_id)],
                    )
            self.full_clean()
            return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Trust-bootstrap records cannot be deleted through the application.")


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
    ATTRIBUTION_VERIFIED_INDIVIDUAL = "verified_individual"
    ATTRIBUTION_ACCOUNT_ONLY = "account_only_unverified"
    ATTRIBUTION_UNKNOWN = "unknown"
    ATTRIBUTION_SYSTEM = "system"
    ATTRIBUTION_IMPORTED = "imported_source"
    ATTRIBUTION_CHOICES = [
        (ATTRIBUTION_VERIFIED_INDIVIDUAL, "Verified individual"),
        (ATTRIBUTION_ACCOUNT_ONLY, "Account only; individual unverified"),
        (ATTRIBUTION_UNKNOWN, "Unknown"),
        (ATTRIBUTION_SYSTEM, "System"),
        (ATTRIBUTION_IMPORTED, "Imported source"),
    ]

    event_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event_sequence = models.PositiveIntegerField(default=0, editable=False)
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
    actor_attribution_status = models.CharField(
        max_length=32, choices=ATTRIBUTION_CHOICES, default=ATTRIBUTION_ACCOUNT_ONLY
    )
    actor_display_name = models.CharField(max_length=255)
    reason = models.TextField()
    identity_policy = models.ForeignKey(
        IdentityPolicyReference, on_delete=models.PROTECT, null=True, blank=True,
        related_name="binding_status_events",
    )
    trust_bootstrap = models.OneToOneField(
        IdentityTrustBootstrap, on_delete=models.PROTECT, null=True, blank=True,
        related_name="verification_event",
    )
    evidence_references = models.JSONField(default=list, blank=True)
    occurred_at = models.DateTimeField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
    effective_at = models.DateTimeField(null=True, blank=True)
    time_quality = models.CharField(
        max_length=16, choices=IndividualAccountBinding.TIME_QUALITY_CHOICES, default="exact"
    )

    class Meta:
        ordering = ["binding_id", "event_sequence"]
        constraints = [
            models.UniqueConstraint(fields=["binding", "event_sequence"], name="identity_binding_event_seq_uniq"),
        ]
        indexes = [
            models.Index(fields=["project_id", "occurred_at"], name="idbind_event_project_occur_idx"),
        ]

    def clean(self):
        super().clean()
        if self.binding_id and self.project_id != self.binding.project_id:
            raise ValidationError("Binding status event and account binding must share one project.")
        if self.identity_policy_id and self.identity_policy.project_id != self.project_id:
            raise ValidationError("Identity policy and binding event must share one project.")
        if self.identity_policy_id:
            # Recheck canonical content digest at the point of reliance, not only at policy creation.
            self.identity_policy.clean()
        if not self.actor_display_name.strip() or not self.reason.strip():
            raise ValidationError("Every binding status event requires actor attribution and a reason.")
        if self.actor_kind == self.ACTOR_INDIVIDUAL and self.actor_account_id is None:
            raise ValidationError({"actor_account": "Individual event attribution requires an authenticated account."})
        if self.trust_bootstrap_id:
            bootstrap = self.trust_bootstrap
            if self.to_status != self.STATUS_VERIFIED or self.identity_policy_id:
                raise ValidationError("A trust-bootstrap reference is valid only for the initial Verified event and cannot replace policy registration.")
            if bootstrap.project_id != self.project_id or bootstrap.binding_id != self.binding_id:
                raise ValidationError("Trust-bootstrap event must match its exact project and initial account binding.")
            if self.actor_account_id != bootstrap.bootstrap_actor_account_id:
                raise ValidationError("Trust-bootstrap event actor must match the preserved bootstrap actor account.")
            if self.actor_identity_id != bootstrap.bootstrap_actor_identity_id:
                raise ValidationError("Trust-bootstrap event actor identity must match the bootstrap record.")
            expected_attribution = (
                self.ATTRIBUTION_VERIFIED_INDIVIDUAL if bootstrap.bootstrap_actor_identity_id
                else self.ATTRIBUTION_ACCOUNT_ONLY
            )
            if self.actor_attribution_status != expected_attribution:
                raise ValidationError("Trust-bootstrap event actor attribution must reflect the evidence actually preserved.")
            if self.occurred_at != bootstrap.occurred_at or self.evidence_references != bootstrap.evidence_basis:
                raise ValidationError("Trust-bootstrap event must preserve the bootstrap occurrence time and exact evidence basis.")
            if self.from_status != self.STATUS_PENDING:
                raise ValidationError("Trust bootstrap may only establish the initial Pending-to-Verified transition.")
        elif self.actor_attribution_status == self.ATTRIBUTION_VERIFIED_INDIVIDUAL:
            if self.actor_account_id is None or self.actor_identity_id is None:
                raise ValidationError("Verified individual attribution requires both account and individual identity.")
            if not self._has_verified_verifier_binding():
                raise ValidationError("Actor cannot be attributed to a verified individual without an applicable Verified account binding.")
        elif self.actor_identity_id is not None:
            raise ValidationError("An unverified, unknown, system or imported actor cannot assert an individual identity.");
        if self.time_quality == IndividualAccountBinding.TIME_UNKNOWN and self.occurred_at is not None:
            raise ValidationError({"occurred_at": "Unknown occurrence time cannot carry a precise timestamp."})
        if self.time_quality != IndividualAccountBinding.TIME_UNKNOWN and self.occurred_at is None:
            raise ValidationError({"occurred_at": "Missing occurrence time must be explicitly marked unknown."})

        previous = self.binding.status_events.order_by("-event_sequence").first()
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

        if self.to_status == self.STATUS_VERIFIED and self.trust_bootstrap_id:
            # The dedicated, one-per-project bootstrap is the only root-establishment path.
            # It is not a general verifier override and it does not register or approve a policy.
            self.trust_bootstrap.clean()
        elif self.to_status == self.STATUS_VERIFIED:
            if self.actor_attribution_status != self.ATTRIBUTION_VERIFIED_INDIVIDUAL:
                raise ValidationError("Verified transition requires independently verified individual attribution for its actor.")
            if self.identity_policy_id is None:
                raise ValidationError("Verified binding requires an explicit project identity policy.")
            if self.identity_policy.current_registration_status != IdentityPolicyReference.REGISTRATION_APPROVED:
                raise ValidationError("Verified binding requires an approved identity-policy registration.")
            if not self.identity_policy.policy_content_sha256:
                raise ValidationError("Verified binding requires a policy with a preserved content digest.")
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
                and item.get("account_provider")
                and item.get("account_subject")
                and IndividualAccountBinding.objects.filter(
                    project_id=self.project_id,
                    individual_id=self.actor_identity_id,
                    account_user_id=self.actor_account_id,
                    account_provider=item.get("account_provider"),
                    account_subject=item.get("account_subject"),
                ).exists()
                for item in authorised
            )
            if not authorised_pair or not self._has_verified_verifier_binding():
                raise ValidationError(
                    "The verifier must match an independently Verified project account binding and the policy-designated immutable account subject."
                )
            if self.identity_policy.effective_from or self.identity_policy.effective_until:
                raise ValidationError(
                    "Policy effective boundaries cannot be positively evaluated until their source precision, "
                    "timezone and inclusive/exclusive interpretation are explicitly represented."
                )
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

    def _has_verified_verifier_binding(self):
        if not self.actor_account_id or not self.actor_identity_id:
            return False
        if not self.occurred_at:
            return False
        authorised = []
        if self.identity_policy_id:
            authorised = self.identity_policy.policy_content.get("authorised_verifiers", [])
        for item in authorised:
            if not isinstance(item, dict):
                continue
            matches = IndividualAccountBinding.objects.filter(
                project_id=self.project_id,
                individual_id=self.actor_identity_id,
                account_user_id=self.actor_account_id,
                account_provider=item.get("account_provider"),
                account_subject=item.get("account_subject"),
            )
            for binding in matches:
                if binding.latest_recorded_status != IndividualAccountBindingStatus.VERIFIED:
                    continue
                latest_status_event = binding.status_events.order_by("-event_sequence").first()
                if latest_status_event is None or latest_status_event.occurred_at is None:
                    continue
                if latest_status_event.occurred_at > self.occurred_at:
                    continue
                if binding.effective_from and self.occurred_at < binding.effective_from:
                    continue
                if binding.effective_until and self.occurred_at > binding.effective_until:
                    continue
                return True
        # For actor-attribution validation outside a target verification, the
        # project binding itself is the evidence; policy matching is checked below.
        if self.actor_attribution_status == self.ATTRIBUTION_VERIFIED_INDIVIDUAL and not self.identity_policy_id:
            candidates = IndividualAccountBinding.objects.filter(
                project_id=self.project_id,
                individual_id=self.actor_identity_id,
                account_user_id=self.actor_account_id,
            )
            for binding in candidates:
                latest_status_event = binding.status_events.order_by("-event_sequence").first()
                if latest_status_event is None or latest_status_event.to_status != IndividualAccountBindingStatus.VERIFIED:
                    continue
                if latest_status_event.occurred_at is None or latest_status_event.occurred_at > self.occurred_at:
                    continue
                if binding.effective_from and self.occurred_at < binding.effective_from:
                    continue
                if binding.effective_until and self.occurred_at > binding.effective_until:
                    continue
                return True
        return False

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Identity-binding status events are immutable; record a new transition.")
        with transaction.atomic():
            if self.to_status == self.STATUS_VERIFIED and connection.vendor == "postgresql":
                with connection.cursor() as cursor:
                    cursor.execute(
                        "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                        [str(self.project_id)],
                    )
            locked_binding = IndividualAccountBinding.objects.select_for_update().get(pk=self.binding_id)
            latest = locked_binding.status_events.order_by("-event_sequence").first()
            self.event_sequence = (latest.event_sequence + 1) if latest else 1
            self.full_clean()
            return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Identity-binding status events cannot be deleted through the application.")
