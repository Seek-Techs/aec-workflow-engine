"""C5-IMPL-02 project membership and role-occupancy history.

These records are separate from authentication, application permission and
approval authority. They preserve sourced participation/role facts without
inferring historical membership or role occupancy.
"""
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import connection, models, transaction
from django.utils import timezone

from .identity import IndividualAccountBinding, IndividualIdentity, _binding_is_verified_at
from .models import HistoricalEventMixin


class ProjectMembership(models.Model):
    """Stable identity for one individual's project-participation relationship."""

    membership_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    individual = models.ForeignKey(
        "history.IndividualIdentity",
        on_delete=models.PROTECT,
        related_name="project_memberships",
    )
    organisation_id = models.UUIDField(null=True, blank=True, db_index=True)
    membership_reference = models.CharField(max_length=120, blank=True)
    source_reference = models.TextField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_project_memberships",
    )
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["recorded_at", "membership_id"]
        indexes = [
            models.Index(fields=["project_id", "individual"], name="hist_member_project_ind_idx"),
        ]

    def clean(self):
        super().clean()
        if not self.source_reference.strip():
            raise ValidationError({"source_reference": "A source or provenance reference is required."})
        if self.membership_reference and not self.membership_reference.strip():
            raise ValidationError({"membership_reference": "A supplied membership reference cannot be blank."})

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("ProjectMembership identity is stable; record lifecycle facts as events.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("ProjectMembership identities cannot be deleted through the application.")


class RoleOccupancy(models.Model):
    """Stable identity for one sourced role appointment in a project context.

    Membership is optional: the design does not impose a universal membership
    prerequisite for role occupancy. A supplied membership must match project
    and individual, but absence is not treated as proof either way.
    """

    role_occupancy_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    individual = models.ForeignKey(
        "history.IndividualIdentity",
        on_delete=models.PROTECT,
        related_name="role_occupancies",
    )
    organisation_id = models.UUIDField(null=True, blank=True, db_index=True)
    role_code = models.CharField(max_length=100)
    role_label = models.CharField(max_length=255)
    membership = models.ForeignKey(
        ProjectMembership,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="role_occupancies",
    )
    source_reference = models.TextField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_role_occupancies",
    )
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["recorded_at", "role_occupancy_id"]
        indexes = [
            models.Index(fields=["project_id", "individual"], name="hist_role_project_ind_idx"),
            models.Index(fields=["project_id", "role_code"], name="hist_role_project_code_idx"),
        ]

    def clean(self):
        super().clean()
        if not self.role_code.strip():
            raise ValidationError({"role_code": "A stable role code is required."})
        if not self.role_label.strip():
            raise ValidationError({"role_label": "A role-label snapshot is required."})
        if not self.source_reference.strip():
            raise ValidationError({"source_reference": "A role appointment source is required."})
        if self.membership_id:
            if self.membership.project_id != self.project_id:
                raise ValidationError("RoleOccupancy and linked ProjectMembership must share one project.")
            if self.membership.individual_id != self.individual_id:
                raise ValidationError("RoleOccupancy and linked ProjectMembership must identify the same individual.")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("RoleOccupancy identity is stable; record lifecycle facts as events.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("RoleOccupancy identities cannot be deleted through the application.")


class ProjectMembershipSupersession(models.Model):
    """Explicit, sourced replacement relationship between two membership identities."""

    supersession_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    predecessor = models.OneToOneField(
        ProjectMembership, on_delete=models.PROTECT, related_name="supersession_as_predecessor"
    )
    successor = models.OneToOneField(
        ProjectMembership, on_delete=models.PROTECT, related_name="supersession_as_successor"
    )
    reason = models.TextField()
    source_reference = models.TextField(blank=True)
    source_reuse_declaration = models.TextField(blank=True, default="")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    actor_identity = models.ForeignKey("history.IndividualIdentity", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    actor_account_binding = models.ForeignKey("history.IndividualAccountBinding", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    actor_attribution_status = models.CharField(max_length=32, default="account_only_unverified")
    occurred_at = models.DateTimeField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
    time_quality = models.CharField(max_length=16, choices=HistoricalEventMixin.TIME_QUALITY_CHOICES, default=HistoricalEventMixin.TIME_EXACT)
    source_time_context = models.JSONField(default=dict, blank=True)

    def clean(self):
        super().clean()
        if self.predecessor_id == self.successor_id:
            raise ValidationError("A membership cannot supersede itself.")
        if self.predecessor_id and self.successor_id:
            if self.predecessor.project_id != self.project_id or self.successor.project_id != self.project_id:
                raise ValidationError("Membership supersession must remain within one project.")
            if self.predecessor.individual_id != self.successor.individual_id:
                raise ValidationError("Membership supersession must preserve the same individual.")
            cursor = self.successor
            visited = {self.predecessor_id}
            while cursor:
                if cursor.pk in visited:
                    raise ValidationError("Membership supersession cannot create a cycle.")
                visited.add(cursor.pk)
                next_link = ProjectMembershipSupersession.objects.filter(predecessor=cursor).exclude(pk=self.pk).select_related("successor").first()
                cursor = next_link.successor if next_link else None
        if not self.reason.strip():
            raise ValidationError("Membership supersession requires a reason.")
        if not (self.source_reference.strip() or self.source_reuse_declaration.strip()):
            raise ValidationError("Membership supersession requires its own source or an explicit source-reuse declaration.")
        if self.time_quality == HistoricalEventMixin.TIME_EXACT and (
            self.occurred_at is None or not timezone.is_aware(self.occurred_at)
        ):
            raise ValidationError("Exact membership supersession time requires an offset-aware occurrence timestamp.")
        if self.time_quality != HistoricalEventMixin.TIME_EXACT and self.occurred_at is not None:
            raise ValidationError("Approximate, date-only or unknown supersession time cannot be stored as an exact instant.")
        if self.time_quality in {HistoricalEventMixin.TIME_APPROXIMATE, HistoricalEventMixin.TIME_DATE_ONLY}:
            _validate_source_time_bounds(
                self.source_time_context, "occurred_at_bounds", self.time_quality, "Membership supersession time"
            )
        if self.actor_attribution_status == "verified_individual":
            if not self.actor_id or not self.actor_identity_id or not self.actor_account_binding_id or self.time_quality != HistoricalEventMixin.TIME_EXACT:
                raise ValidationError("Verified supersession actor requires account, stable identity, binding and exact occurrence time.")
            binding = self.actor_account_binding
            if binding.project_id != self.project_id or binding.individual_id != self.actor_identity_id or binding.account_user_id != self.actor_id or not _binding_is_verified_at(binding, self.occurred_at):
                raise ValidationError("Supersession actor binding does not verify the actor at the event time.")
        else:
            if self.actor_identity_id is not None:
                raise ValidationError("Unverified supersession attribution cannot assert an individual identity.")
            if self.actor_account_binding_id:
                binding = self.actor_account_binding
                if binding.project_id != self.project_id or binding.account_user_id != self.actor_id:
                    raise ValidationError("Unverified supersession binding context must match project and account.")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Membership supersession relationships are immutable.")
        with transaction.atomic():
            if connection.vendor == "postgresql":
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", [str(self.project_id)])
            self.full_clean()
            return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Membership supersession relationships cannot be deleted.")


class RoleOccupancySupersession(models.Model):
    """Explicit, sourced replacement relationship between two role appointments."""

    supersession_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    predecessor = models.OneToOneField(
        RoleOccupancy, on_delete=models.PROTECT, related_name="supersession_as_predecessor"
    )
    successor = models.OneToOneField(
        RoleOccupancy, on_delete=models.PROTECT, related_name="supersession_as_successor"
    )
    reason = models.TextField()
    source_reference = models.TextField(blank=True)
    source_reuse_declaration = models.TextField(blank=True, default="")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    actor_identity = models.ForeignKey("history.IndividualIdentity", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    actor_account_binding = models.ForeignKey("history.IndividualAccountBinding", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    actor_attribution_status = models.CharField(max_length=32, default="account_only_unverified")
    occurred_at = models.DateTimeField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
    time_quality = models.CharField(max_length=16, choices=HistoricalEventMixin.TIME_QUALITY_CHOICES, default=HistoricalEventMixin.TIME_EXACT)
    source_time_context = models.JSONField(default=dict, blank=True)

    def clean(self):
        super().clean()
        if self.predecessor_id == self.successor_id:
            raise ValidationError("A role appointment cannot supersede itself.")
        if self.predecessor_id and self.successor_id:
            if self.predecessor.project_id != self.project_id or self.successor.project_id != self.project_id:
                raise ValidationError("Role supersession must remain within one project.")
            if self.predecessor.individual_id != self.successor.individual_id:
                raise ValidationError("Role supersession must preserve the same individual.")
            cursor = self.successor
            visited = {self.predecessor_id}
            while cursor:
                if cursor.pk in visited:
                    raise ValidationError("Role supersession cannot create a cycle.")
                visited.add(cursor.pk)
                next_link = RoleOccupancySupersession.objects.filter(predecessor=cursor).exclude(pk=self.pk).select_related("successor").first()
                cursor = next_link.successor if next_link else None
        if not self.reason.strip():
            raise ValidationError("Role supersession requires a reason.")
        if not (self.source_reference.strip() or self.source_reuse_declaration.strip()):
            raise ValidationError("Role supersession requires its own source or an explicit source-reuse declaration.")
        if self.time_quality == HistoricalEventMixin.TIME_EXACT and (
            self.occurred_at is None or not timezone.is_aware(self.occurred_at)
        ):
            raise ValidationError("Exact role supersession time requires an offset-aware occurrence timestamp.")
        if self.time_quality != HistoricalEventMixin.TIME_EXACT and self.occurred_at is not None:
            raise ValidationError("Approximate, date-only or unknown supersession time cannot be stored as an exact instant.")
        if self.time_quality in {HistoricalEventMixin.TIME_APPROXIMATE, HistoricalEventMixin.TIME_DATE_ONLY}:
            _validate_source_time_bounds(
                self.source_time_context, "occurred_at_bounds", self.time_quality, "Role supersession time"
            )
        if self.actor_attribution_status == "verified_individual":
            if not self.actor_id or not self.actor_identity_id or not self.actor_account_binding_id or self.time_quality != HistoricalEventMixin.TIME_EXACT:
                raise ValidationError("Verified supersession actor requires account, stable identity, binding and exact occurrence time.")
            binding = self.actor_account_binding
            if binding.project_id != self.project_id or binding.individual_id != self.actor_identity_id or binding.account_user_id != self.actor_id or not _binding_is_verified_at(binding, self.occurred_at):
                raise ValidationError("Supersession actor binding does not verify the actor at the event time.")
        else:
            if self.actor_identity_id is not None:
                raise ValidationError("Unverified supersession attribution cannot assert an individual identity.")
            if self.actor_account_binding_id:
                binding = self.actor_account_binding
                if binding.project_id != self.project_id or binding.account_user_id != self.actor_id:
                    raise ValidationError("Unverified supersession binding context must match project and account.")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Role supersession relationships are immutable.")
        with transaction.atomic():
            if connection.vendor == "postgresql":
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", [str(self.project_id)])
            self.full_clean()
            return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Role supersession relationships cannot be deleted.")


class _MembershipRoleEventMixin(HistoricalEventMixin):
    STATUS_ACTIVE = "active"
    STATUS_SUSPENDED = "suspended"
    STATUS_ENDED = "ended"
    STATUS_SUPERSEDED = "superseded"
    STATUS_CHOICES = [
        (STATUS_ACTIVE, "Active"),
        (STATUS_SUSPENDED, "Suspended"),
        (STATUS_ENDED, "Ended"),
        (STATUS_SUPERSEDED, "Superseded"),
    ]

    EVENT_COMMENCED = "commenced"
    EVENT_APPOINTED = "appointed"
    EVENT_SUSPENDED = "suspended"
    EVENT_REINSTATED = "reinstated"
    EVENT_ENDED = "ended"
    EVENT_SUPERSEDED = "superseded"
    EVENT_CHOICES = [
        (EVENT_COMMENCED, "Membership commenced"),
        (EVENT_APPOINTED, "Role appointed"),
        (EVENT_SUSPENDED, "Suspended"),
        (EVENT_REINSTATED, "Reinstated"),
        (EVENT_ENDED, "Ended"),
        (EVENT_SUPERSEDED, "Superseded"),
    ]

    event_sequence = models.PositiveIntegerField(editable=False)
    event_type = models.CharField(max_length=16, choices=EVENT_CHOICES)
    from_status = models.CharField(max_length=16, blank=True, choices=STATUS_CHOICES)
    to_status = models.CharField(max_length=16, choices=STATUS_CHOICES)
    effective_at = models.DateTimeField(null=True, blank=True)
    event_data = models.JSONField(default=dict, blank=True)
    source_time_context = models.JSONField(default=dict, blank=True)
    effective_time_quality = models.CharField(
        max_length=16, choices=HistoricalEventMixin.TIME_QUALITY_CHOICES, blank=True, default=""
    )
    actor_identity = models.ForeignKey(
        "history.IndividualIdentity", on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    actor_account_binding = models.ForeignKey(
        "history.IndividualAccountBinding", on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    actor_attribution_status = models.CharField(
        max_length=32,
        choices=[
            ("verified_individual", "Verified individual"),
            ("account_only_unverified", "Account only; individual unverified"),
            ("unknown", "Unknown"),
            ("disputed", "Disputed"),
            ("system", "System"),
            ("imported_source", "Imported source"),
        ],
        default="account_only_unverified",
    )
    source_reuse_declaration = models.TextField(blank=True, default="")

    def validate_attribution(self):
        if self.actor_kind == self.ACTOR_INDIVIDUAL and self.actor_id is None:
            raise ValidationError({"actor": "Individual account attribution requires an authenticated account."})
        if not self.actor_display_name.strip():
            raise ValidationError({"actor_display_name": "An actor/source attribution snapshot is required."})
        if self.time_quality == self.TIME_EXACT and self.occurred_at is None:
            raise ValidationError({"occurred_at": "Exact occurrence time requires an exact timestamp."})
        if self.time_quality != self.TIME_EXACT and self.occurred_at is not None:
            raise ValidationError({"occurred_at": "Imprecise occurrence time cannot be represented as an exact timestamp."})

    class Meta(HistoricalEventMixin.Meta):
        abstract = True

    def validate_transition(self, latest, initial_event_type):
        if not isinstance(self.source_time_context, dict):
            raise ValidationError({"source_time_context": "Source time context must be a structured object."})
        if self.time_quality == self.TIME_EXACT:
            if self.occurred_at is None or not timezone.is_aware(self.occurred_at):
                raise ValidationError({"occurred_at": "Exact occurrence time requires an offset-aware exact timestamp."})
        elif self.occurred_at is not None:
            raise ValidationError({"occurred_at": "Approximate, date-only and unknown occurrence times must not be stored as exact timestamps."})
        if self.time_quality in {self.TIME_APPROXIMATE, self.TIME_DATE_ONLY}:
            _validate_source_time_bounds(
                self.source_time_context, "occurred_at_bounds", self.time_quality, "Occurrence time"
            )
        if self.effective_time_quality == self.TIME_EXACT and (
            self.effective_at is None or not timezone.is_aware(self.effective_at)
        ):
            raise ValidationError({"effective_at": "Exact effective time requires an offset-aware exact timestamp."})
        if self.effective_time_quality != self.TIME_EXACT and self.effective_at is not None:
            raise ValidationError({"effective_at": "Approximate, date-only and unknown effective times must not be stored as exact timestamps."})
        if self.effective_time_quality in {self.TIME_APPROXIMATE, self.TIME_DATE_ONLY}:
            _validate_source_time_bounds(
                self.source_time_context, "effective_at_bounds", self.effective_time_quality, "Effective time"
            )
        if self.actor_kind == self.ACTOR_SYSTEM and self.actor_attribution_status != "system":
            raise ValidationError("System actor kind must retain system attribution status.")
        if self.actor_kind == self.ACTOR_IMPORTED and self.actor_attribution_status != "imported_source":
            raise ValidationError("Imported actor kind must retain imported-source attribution status.")
        if self.actor_kind == self.ACTOR_INDIVIDUAL and self.actor_attribution_status in {"system", "imported_source"}:
            raise ValidationError("Individual actor kind cannot be classified as system or imported-source attribution.")
        if self.actor_attribution_status == "verified_individual":
            if not self.actor_id or not self.actor_identity_id or not self.actor_account_binding_id:
                raise ValidationError("Verified individual event attribution requires account, stable identity and account-binding record.")
            binding = self.actor_account_binding
            if binding.project_id != self.project_id or binding.individual_id != self.actor_identity_id or binding.account_user_id != self.actor_id:
                raise ValidationError("Actor account binding must match the event project, account and stable individual.")
            if self.time_quality != self.TIME_EXACT or not _binding_is_verified_at(binding, self.occurred_at):
                raise ValidationError("Actor binding must prove Verified status at the exact event occurrence time.")
        else:
            if self.actor_identity_id is not None:
                raise ValidationError("Unverified, disputed, unknown, system or imported attribution cannot assert an individual identity.")
            if self.actor_account_binding_id:
                binding = self.actor_account_binding
                if binding.project_id != self.project_id or binding.account_user_id != self.actor_id:
                    raise ValidationError("Unverified actor binding context must match the event project and authenticated account.")
        if not isinstance(self.event_data, dict):
            raise ValidationError({"event_data": "Event data must be a structured object."})
        if not (self.source_reference.strip() or self.source_reuse_declaration.strip()):
            self.event_data["provenance_status"] = "missing"
        elif self.source_reuse_declaration.strip():
            self.event_data["provenance_status"] = "explicit_source_reuse"
        else:
            self.event_data["provenance_status"] = "event_specific_source"
        if latest is None:
            if self.from_status:
                raise ValidationError({"from_status": "The first lifecycle event must not have a prior status."})
            if self.to_status != self.STATUS_ACTIVE or self.event_type != initial_event_type:
                raise ValidationError("The first lifecycle event must establish the active state.")
            return
        if self.from_status != latest.to_status:
            raise ValidationError({"from_status": "The event must continue the latest recorded status chain."})
        allowed = {
            self.STATUS_ACTIVE: {self.STATUS_SUSPENDED, self.STATUS_ENDED, self.STATUS_SUPERSEDED},
            self.STATUS_SUSPENDED: {self.STATUS_ACTIVE, self.STATUS_ENDED, self.STATUS_SUPERSEDED},
            self.STATUS_ENDED: set(),
            self.STATUS_SUPERSEDED: set(),
        }
        if self.to_status not in allowed.get(latest.to_status, set()):
            raise ValidationError("The requested lifecycle transition is not permitted.")
        expected_event = {
            self.STATUS_SUSPENDED: self.EVENT_SUSPENDED,
            self.STATUS_ACTIVE: self.EVENT_REINSTATED,
            self.STATUS_ENDED: self.EVENT_ENDED,
            self.STATUS_SUPERSEDED: self.EVENT_SUPERSEDED,
        }[self.to_status]
        if self.event_type != expected_event:
            raise ValidationError({"event_type": "Event type does not match the requested status transition."})
        if self.to_status in {self.STATUS_SUSPENDED, self.STATUS_ENDED, self.STATUS_SUPERSEDED} and not self.reason.strip():
            raise ValidationError({"reason": "Suspension, ending or supersession requires a reason."})
        if latest.effective_at and self.effective_at and self.effective_at < latest.effective_at:
            raise ValidationError({"effective_at": "Lifecycle effective times cannot move backwards in event sequence."})

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Membership and role lifecycle events are immutable; record a new event.")
        if not self.effective_time_quality:
            self.effective_time_quality = self.TIME_EXACT if self.effective_at is not None else self.TIME_UNKNOWN
        if self.actor_kind == self.ACTOR_SYSTEM and self.actor_attribution_status == "account_only_unverified":
            self.actor_attribution_status = "system"
        elif self.actor_kind == self.ACTOR_IMPORTED and self.actor_attribution_status == "account_only_unverified":
            self.actor_attribution_status = "imported_source"
        elif self.actor_id is None and self.actor_attribution_status == "account_only_unverified":
            self.actor_attribution_status = "unknown"
        parent_field = self.parent_fk_name
        parent_id = getattr(self, f"{parent_field}_id")
        parent_model = self._meta.get_field(parent_field).remote_field.model
        with transaction.atomic():
            parent_model.objects.select_for_update().get(pk=parent_id)
            latest = self.__class__.objects.filter(
                **{f"{parent_field}_id": parent_id}
            ).order_by("-event_sequence").first()
            self.event_sequence = (latest.event_sequence + 1) if latest else 1
            self.full_clean()
            return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Membership and role lifecycle events cannot be deleted through the application.")


class ProjectMembershipEvent(_MembershipRoleEventMixin):
    """Append-only membership commencement, suspension, reinstatement or end."""

    parent_fk_name = "membership"

    supersession = models.OneToOneField(
        ProjectMembershipSupersession, on_delete=models.PROTECT, null=True, blank=True, related_name="lifecycle_event"
    )
    membership = models.ForeignKey(
        ProjectMembership,
        on_delete=models.PROTECT,
        related_name="lifecycle_events",
    )

    class Meta(_MembershipRoleEventMixin.Meta):
        abstract = False
        constraints = [
            models.UniqueConstraint(
                fields=["membership", "event_sequence"],
                name="hist_member_event_seq_uniq",
            ),
        ]
        indexes = [
            models.Index(fields=["project_id", "occurred_at"], name="hist_member_event_occur_idx"),
            models.Index(fields=["membership", "event_sequence"], name="hist_member_event_order_idx"),
        ]

    def clean(self):
        super().clean()
        if self.membership_id and self.project_id != self.membership.project_id:
            raise ValidationError("ProjectMembershipEvent and ProjectMembership must share one project.")
        latest = None
        if self.membership_id:
            latest = ProjectMembershipEvent.objects.filter(
                membership_id=self.membership_id
            ).exclude(pk=self.pk).order_by("-event_sequence").first()
        self.validate_transition(latest, self.EVENT_COMMENCED)
        if self.event_type == self.EVENT_SUPERSEDED:
            if not self.supersession_id or self.supersession.predecessor_id != self.membership_id:
                raise ValidationError("A superseded membership event requires an explicit matching supersession relationship.")
        elif self.supersession_id:
            raise ValidationError("A supersession relationship may only accompany a superseded lifecycle event.")


class RoleOccupancyEvent(_MembershipRoleEventMixin):
    """Append-only role appointment, suspension, reinstatement or end."""

    parent_fk_name = "role_occupancy"

    supersession = models.OneToOneField(
        RoleOccupancySupersession, on_delete=models.PROTECT, null=True, blank=True, related_name="lifecycle_event"
    )
    role_occupancy = models.ForeignKey(
        RoleOccupancy,
        on_delete=models.PROTECT,
        related_name="lifecycle_events",
    )

    class Meta(_MembershipRoleEventMixin.Meta):
        abstract = False
        constraints = [
            models.UniqueConstraint(
                fields=["role_occupancy", "event_sequence"],
                name="hist_role_event_seq_uniq",
            ),
        ]
        indexes = [
            models.Index(fields=["project_id", "occurred_at"], name="hist_role_event_occur_idx"),
            models.Index(fields=["role_occupancy", "event_sequence"], name="hist_role_event_order_idx"),
        ]

    def clean(self):
        super().clean()
        if self.role_occupancy_id and self.project_id != self.role_occupancy.project_id:
            raise ValidationError("RoleOccupancyEvent and RoleOccupancy must share one project.")
        latest = None
        if self.role_occupancy_id:
            latest = RoleOccupancyEvent.objects.filter(
                role_occupancy_id=self.role_occupancy_id
            ).exclude(pk=self.pk).order_by("-event_sequence").first()
        self.validate_transition(latest, self.EVENT_APPOINTED)
        if self.event_type == self.EVENT_SUPERSEDED:
            if not self.supersession_id or self.supersession.predecessor_id != self.role_occupancy_id:
                raise ValidationError("A superseded role event requires an explicit matching supersession relationship.")
        elif self.supersession_id:
            raise ValidationError("A supersession relationship may only accompany a superseded lifecycle event.")


def _parse_time_bound(value):
    from datetime import datetime
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if not timezone.is_aware(parsed):
        raise ValueError("Historical time bounds must include an explicit timezone.")
    return parsed


def _validate_source_time_bounds(context, key, quality, label):
    if not isinstance(context, dict):
        raise ValidationError({"source_time_context": f"{label} source-time context must be a structured object."})
    bounds = context.get(key)
    if (
        not isinstance(bounds, dict)
        or not bounds.get("lower")
        or not bounds.get("upper")
        or not isinstance(bounds.get("lower_inclusive"), bool)
        or not isinstance(bounds.get("upper_inclusive"), bool)
    ):
        raise ValidationError(
            {"source_time_context": f"{label} requires source bounds and explicit inclusive/exclusive semantics."}
        )
    if not isinstance(context.get("source_representation"), str) or not context["source_representation"].strip():
        raise ValidationError({"source_time_context": f"{label} requires the original source time representation."})
    if quality == HistoricalEventMixin.TIME_DATE_ONLY and not (
        isinstance(context.get("source_timezone"), str) and context["source_timezone"].strip()
    ):
        raise ValidationError({"source_time_context": f"{label} date-only values require the source timezone."})
    lower = _parse_time_bound(bounds["lower"])
    upper = _parse_time_bound(bounds["upper"])
    if upper < lower:
        raise ValidationError({"source_time_context": f"{label} source time bounds are contradictory."})


def _time_relation(value, quality, bounds, at):
    """Return before, after or unresolved without coercing imprecise dates to instants."""
    if quality == HistoricalEventMixin.TIME_UNKNOWN:
        return "unresolved"
    if quality == HistoricalEventMixin.TIME_EXACT:
        if value is None or not timezone.is_aware(value):
            return "unresolved"
        return "before" if value <= at else "after"
    if quality not in {HistoricalEventMixin.TIME_APPROXIMATE, HistoricalEventMixin.TIME_DATE_ONLY}:
        return "unresolved"
    if (
        not isinstance(bounds, dict)
        or not bounds.get("lower")
        or not bounds.get("upper")
        or not isinstance(bounds.get("lower_inclusive"), bool)
        or not isinstance(bounds.get("upper_inclusive"), bool)
    ):
        return "unresolved"
    try:
        lower = _parse_time_bound(bounds["lower"])
        upper = _parse_time_bound(bounds["upper"])
    except (TypeError, ValueError):
        return "unresolved"
    if upper < lower:
        return "unresolved"
    # A closed/open upper boundary at T is wholly at or before T. A lower
    # boundary at T is after T only when it is explicitly exclusive; if
    # inclusive, the interval may include T and later values, so it is unresolved.
    if upper <= at:
        return "before"
    if lower > at or (lower == at and not bounds["lower_inclusive"]):
        return "after"
    return "unresolved"


def _time_interval(value, quality, bounds):
    if quality == HistoricalEventMixin.TIME_EXACT:
        if value is None or not timezone.is_aware(value):
            return None
        return (value, value)
    if quality not in {HistoricalEventMixin.TIME_APPROXIMATE, HistoricalEventMixin.TIME_DATE_ONLY}:
        return None
    if not isinstance(bounds, dict) or not bounds.get("lower") or not bounds.get("upper"):
        return None
    try:
        lower = _parse_time_bound(bounds["lower"])
        upper = _parse_time_bound(bounds["upper"])
    except (TypeError, ValueError):
        return None
    if upper < lower:
        return None
    return (lower, upper)


def _reconstruct_lifecycle(events, at, view):
    if not timezone.is_aware(at):
        raise ValueError("Historical query time must be offset-aware.")
    if view not in {"as_known_then", "as_now_understood"}:
        raise ValueError("view must be as_known_then or as_now_understood.")

    ordered = list(events.order_by("event_sequence"))
    visible = []
    unresolved = []
    incomplete = False
    state = None
    future_only = False
    chronology_blocked = False
    previous_occurrence_interval = None
    for event in ordered:
        recorded_visible = event.recorded_at <= at
        event_time_context = event.source_time_context if isinstance(event.source_time_context, dict) else {}
        occurrence = _time_relation(
            event.occurred_at,
            event.time_quality,
            event_time_context.get("occurred_at_bounds"),
            at,
        )
        if view == "as_known_then":
            include = recorded_visible
        else:
            include = occurrence != "after"
        if not include:
            # A future predecessor is not part of the As Now Understood state
            # at T, but a later sequence event must not leap over it and create
            # a definite state if that later event is back-dated before T.
            chronology_blocked = True
            future_only = True
            continue
        visible.append(event)

        if occurrence == "after":
            future_only = True
            chronology_blocked = True
            continue
        if occurrence == "unresolved":
            incomplete = True
            chronology_blocked = True
            unresolved.append({
                "event_id": str(event.event_id),
                "event_sequence": event.event_sequence,
                "event_type": event.event_type,
                "reason": "occurrence_time_imprecise_or_unknown",
                "time_quality": event.time_quality,
                "occurred_at": event.occurred_at,
                "source_time_context": event.source_time_context,
                "recorded_at": event.recorded_at,
            })
            continue

        if chronology_blocked:
            incomplete = True
            unresolved.append({
                "event_id": str(event.event_id),
                "event_sequence": event.event_sequence,
                "event_type": event.event_type,
                "reason": "predecessor_chronology_unresolved",
                "recorded_at": event.recorded_at,
            })
            continue
        current_occurrence_interval = _time_interval(
            event.occurred_at,
            event.time_quality,
            event_time_context.get("occurred_at_bounds"),
        )
        if current_occurrence_interval is None:
            incomplete = True
            chronology_blocked = True
            unresolved.append({
                "event_id": str(event.event_id),
                "event_sequence": event.event_sequence,
                "event_type": event.event_type,
                "reason": "occurrence_interval_unavailable",
                "recorded_at": event.recorded_at,
            })
            continue
        if previous_occurrence_interval is not None and current_occurrence_interval[0] < previous_occurrence_interval[1]:
            incomplete = True
            chronology_blocked = True
            unresolved.append({
                "event_id": str(event.event_id),
                "event_sequence": event.event_sequence,
                "event_type": event.event_type,
                "reason": "occurrence_sequence_conflict",
                "previous_event_sequence": event.event_sequence - 1,
                "occurred_at": event.occurred_at,
                "source_time_context": event_time_context,
                "recorded_at": event.recorded_at,
            })
            continue
        previous_occurrence_interval = current_occurrence_interval

        effective = _time_relation(
            event.effective_at,
            event.effective_time_quality,
            event_time_context.get("effective_at_bounds"),
            at,
        )
        if effective == "after":
            future_only = True
            chronology_blocked = True
            continue
        if effective == "unresolved":
            incomplete = True
            chronology_blocked = True
            unresolved.append({
                "event_id": str(event.event_id),
                "event_sequence": event.event_sequence,
                "event_type": event.event_type,
                "reason": "effective_time_imprecise_or_unknown",
                "effective_time_quality": event.effective_time_quality,
                "effective_at": event.effective_at,
                "source_time_context": event.source_time_context,
                "recorded_at": event.recorded_at,
            })
            continue

        if state is not None and event.from_status != state:
            incomplete = True
            chronology_blocked = True
            unresolved.append({
                "event_id": str(event.event_id),
                "event_sequence": event.event_sequence,
                "event_type": event.event_type,
                "reason": "status_chain_conflict",
                "expected_from_status": state,
                "recorded_from_status": event.from_status,
                "recorded_at": event.recorded_at,
            })
            continue
        state = event.to_status

    result_status = state if state is not None else (
        "not_yet_effective" if visible and future_only and not incomplete else "unknown"
    )
    return {
        "view": view,
        "at": at,
        "status": result_status,
        "coverage": "incomplete" if incomplete or result_status == "unknown" else "complete",
        "event_count": len(visible),
        "unresolved_event_count": len(unresolved),
        "unresolved_events": unresolved,
        "events": [
            {
                "event_id": str(event.event_id),
                "event_sequence": event.event_sequence,
                "event_type": event.event_type,
                "from_status": event.from_status,
                "to_status": event.to_status,
                "occurred_at": event.occurred_at,
                "recorded_at": event.recorded_at,
                "effective_at": event.effective_at,
                "recorded_after_query_time": event.recorded_at > at,
                "source_reference": event.source_reference,
                "source_reuse_declaration": event.source_reuse_declaration,
                "provenance_status": event.event_data.get("provenance_status", "missing"),
                "actor_account_id": event.actor_id,
                "actor_display_name": event.actor_display_name,
                "actor_kind": event.actor_kind,
                "actor_identity_id": str(event.actor_identity_id) if event.actor_identity_id else None,
                "actor_account_binding_id": str(event.actor_account_binding_id) if event.actor_account_binding_id else None,
                "actor_attribution_status": event.actor_attribution_status,
                "time_quality": event.time_quality,
                "effective_time_quality": event.effective_time_quality,
                "source_time_context": event.source_time_context,
                "supersession_id": str(event.supersession_id) if event.supersession_id else None,
                "supersession_relationship": (
                    {
                        "supersession_id": str(event.supersession.supersession_id),
                        "predecessor_id": str(event.supersession.predecessor_id),
                        "successor_id": str(event.supersession.successor_id),
                        "project_id": str(event.supersession.project_id),
                        "reason": event.supersession.reason,
                        "source_reference": event.supersession.source_reference,
                        "source_reuse_declaration": event.supersession.source_reuse_declaration,
                        "occurred_at": event.supersession.occurred_at,
                        "recorded_at": event.supersession.recorded_at,
                        "time_quality": event.supersession.time_quality,
                        "source_time_context": event.supersession.source_time_context,
                        "actor_account_id": event.supersession.actor_id,
                        "actor_identity_id": str(event.supersession.actor_identity_id) if event.supersession.actor_identity_id else None,
                        "actor_account_binding_id": str(event.supersession.actor_account_binding_id) if event.supersession.actor_account_binding_id else None,
                        "actor_attribution_status": event.supersession.actor_attribution_status,
                    }
                    if event.supersession_id else None
                ),
            }
            for event in visible
        ],
    }

def reconstruct_project_membership(membership, at, view):
    """Reconstruct one membership's lifecycle; this is not the HIS-01 project query."""
    return _reconstruct_lifecycle(membership.lifecycle_events, at, view)


def reconstruct_role_occupancy(role_occupancy, at, view):
    """Reconstruct one role appointment's lifecycle; this is not the HIS-01 project query."""
    return _reconstruct_lifecycle(role_occupancy.lifecycle_events, at, view)


def start_project_membership(*, project_id, individual, created_by, organisation_id=None,
                             membership_reference="", source_reference, actor, actor_display_name,
                             occurred_at, effective_at, reason="Membership commenced",
                             actor_kind=HistoricalEventMixin.ACTOR_INDIVIDUAL, time_quality=HistoricalEventMixin.TIME_EXACT,
                             source_time_context=None, effective_time_quality=None):
    with transaction.atomic():
        membership = ProjectMembership.objects.create(
            project_id=project_id,
            individual=individual,
            organisation_id=organisation_id,
            membership_reference=membership_reference,
            source_reference=source_reference,
            created_by=created_by,
        )
        event = ProjectMembershipEvent(
            membership=membership,
            project_id=project_id,
            event_sequence=1,
            event_type=ProjectMembershipEvent.EVENT_COMMENCED,
            from_status="",
            to_status=ProjectMembershipEvent.STATUS_ACTIVE,
            actor=actor,
            actor_kind=actor_kind,
            actor_display_name=actor_display_name,
            occurred_at=occurred_at,
            effective_at=effective_at,
            reason=reason,
            time_quality=time_quality,
            source_reference=source_reference,
            source_time_context=source_time_context or {},
            effective_time_quality=effective_time_quality or ("exact" if effective_at is not None else "unknown"),
        )
        event.save()
        return membership, event


def record_project_membership_transition(*, membership, to_status, actor, actor_display_name,
                                         occurred_at, effective_at, reason="",
                                         actor_kind=HistoricalEventMixin.ACTOR_INDIVIDUAL,
                                         time_quality=HistoricalEventMixin.TIME_EXACT,
                                         source_reference="", source_reuse_declaration="",
                                         source_time_context=None, event_data=None,
                                         actor_identity=None, actor_account_binding=None,
                                         actor_attribution_status="account_only_unverified",
                                         effective_time_quality=None, supersession=None):
    with transaction.atomic():
        membership = ProjectMembership.objects.select_for_update().get(pk=membership.pk)
        latest = membership.lifecycle_events.order_by("-event_sequence").first()
        from_status = latest.to_status if latest else ""
        event_type = {
            ProjectMembershipEvent.STATUS_SUSPENDED: ProjectMembershipEvent.EVENT_SUSPENDED,
            ProjectMembershipEvent.STATUS_ACTIVE: ProjectMembershipEvent.EVENT_REINSTATED,
            ProjectMembershipEvent.STATUS_ENDED: ProjectMembershipEvent.EVENT_ENDED,
            ProjectMembershipEvent.STATUS_SUPERSEDED: ProjectMembershipEvent.EVENT_SUPERSEDED,
        }.get(to_status, "")
        event = ProjectMembershipEvent(
            membership=membership,
            project_id=membership.project_id,
            event_type=event_type,
            from_status=from_status,
            to_status=to_status,
            actor=actor,
            actor_kind=actor_kind,
            actor_display_name=actor_display_name,
            occurred_at=occurred_at,
            effective_at=effective_at,
            reason=reason,
            time_quality=time_quality,
            source_reference=source_reference or "",
            source_reuse_declaration=source_reuse_declaration or "",
            source_time_context=source_time_context or {},
            event_data=event_data or {},
            actor_identity=actor_identity,
            actor_account_binding=actor_account_binding,
            actor_attribution_status=actor_attribution_status,
            effective_time_quality=effective_time_quality or ("exact" if effective_at is not None else "unknown"),
            supersession=supersession,
        )
        event.save()
        return event

def start_role_occupancy(*, project_id, individual, role_code, role_label, created_by,
                         source_reference, actor, actor_display_name, occurred_at, effective_at,
                         organisation_id=None, membership=None, reason="Role appointed",
                         actor_kind=HistoricalEventMixin.ACTOR_INDIVIDUAL,
                         time_quality=HistoricalEventMixin.TIME_EXACT, source_time_context=None,
                         effective_time_quality=None):
    with transaction.atomic():
        role = RoleOccupancy.objects.create(
            project_id=project_id,
            individual=individual,
            organisation_id=organisation_id,
            role_code=role_code,
            role_label=role_label,
            membership=membership,
            source_reference=source_reference,
            created_by=created_by,
        )
        event = RoleOccupancyEvent(
            role_occupancy=role,
            project_id=project_id,
            event_sequence=1,
            event_type=RoleOccupancyEvent.EVENT_APPOINTED,
            from_status="",
            to_status=RoleOccupancyEvent.STATUS_ACTIVE,
            actor=actor,
            actor_kind=actor_kind,
            actor_display_name=actor_display_name,
            occurred_at=occurred_at,
            effective_at=effective_at,
            reason=reason,
            time_quality=time_quality,
            source_reference=source_reference,
            source_time_context=source_time_context or {},
            effective_time_quality=effective_time_quality or ("exact" if effective_at is not None else "unknown"),
        )
        event.save()
        return role, event


def record_role_occupancy_transition(*, role_occupancy, to_status, actor, actor_display_name,
                                     occurred_at, effective_at, reason="",
                                     actor_kind=HistoricalEventMixin.ACTOR_INDIVIDUAL,
                                     time_quality=HistoricalEventMixin.TIME_EXACT,
                                     source_reference="", source_reuse_declaration="",
                                     source_time_context=None, event_data=None,
                                     actor_identity=None, actor_account_binding=None,
                                     actor_attribution_status="account_only_unverified",
                                     effective_time_quality=None, supersession=None):
    with transaction.atomic():
        role_occupancy = RoleOccupancy.objects.select_for_update().get(pk=role_occupancy.pk)
        latest = role_occupancy.lifecycle_events.order_by("-event_sequence").first()
        from_status = latest.to_status if latest else ""
        event_type = {
            RoleOccupancyEvent.STATUS_SUSPENDED: RoleOccupancyEvent.EVENT_SUSPENDED,
            RoleOccupancyEvent.STATUS_ACTIVE: RoleOccupancyEvent.EVENT_REINSTATED,
            RoleOccupancyEvent.STATUS_ENDED: RoleOccupancyEvent.EVENT_ENDED,
            RoleOccupancyEvent.STATUS_SUPERSEDED: RoleOccupancyEvent.EVENT_SUPERSEDED,
        }.get(to_status, "")
        event = RoleOccupancyEvent(
            role_occupancy=role_occupancy,
            project_id=role_occupancy.project_id,
            event_type=event_type,
            from_status=from_status,
            to_status=to_status,
            actor=actor,
            actor_kind=actor_kind,
            actor_display_name=actor_display_name,
            occurred_at=occurred_at,
            effective_at=effective_at,
            reason=reason,
            time_quality=time_quality,
            source_reference=source_reference or "",
            source_reuse_declaration=source_reuse_declaration or "",
            source_time_context=source_time_context or {},
            event_data=event_data or {},
            actor_identity=actor_identity,
            actor_account_binding=actor_account_binding,
            actor_attribution_status=actor_attribution_status,
            effective_time_quality=effective_time_quality or ("exact" if effective_at is not None else "unknown"),
            supersession=supersession,
        )
        event.save()
        return event