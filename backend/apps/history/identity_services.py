"""Controlled creation and lifecycle services for C5-IMPL-01 identity records."""
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .identity import (
    IdentityBindingStatusEvent,
    IdentityPolicyRegistrationEvent,
    IdentityPolicyReference,
    IndividualAccountBinding,
)


class IdentityBindingError(ValueError):
    """Raised when an identity binding cannot be safely recorded."""


@transaction.atomic
def create_pending_account_binding(
    *, project_id, individual, account_provider, account_subject,
    source_reference, established_by, account_user=None,
    evidence_references=None, occurred_at=None, effective_from=None,
    effective_until=None, time_quality=IndividualAccountBinding.TIME_EXACT,
    actor_display_name=None,
):
    """Create a project-scoped account binding and its initial Pending event atomically."""
    binding = IndividualAccountBinding(
        project_id=project_id,
        individual=individual,
        account_provider=account_provider,
        account_subject=account_subject,
        account_user=account_user,
        source_reference=source_reference,
        evidence_references=evidence_references or [],
        established_by=established_by,
        occurred_at=occurred_at if occurred_at is not None else timezone.now(),
        effective_from=effective_from,
        effective_until=effective_until,
        time_quality=time_quality,
    )
    if time_quality == IndividualAccountBinding.TIME_UNKNOWN:
        binding.occurred_at = None
    binding.save()
    event = IdentityBindingStatusEvent(
        project_id=project_id,
        binding=binding,
        from_status=None,
        to_status=IdentityBindingStatusEvent.STATUS_PENDING,
        actor_account=established_by,
        actor_identity=None,
        actor_kind=IdentityBindingStatusEvent.ACTOR_INDIVIDUAL,
        actor_attribution_status=IdentityBindingStatusEvent.ATTRIBUTION_ACCOUNT_ONLY,
        actor_display_name=actor_display_name or established_by.get_username(),
        reason="Binding recorded; identity attribution remains pending verification.",
        evidence_references=evidence_references or [],
        occurred_at=binding.occurred_at,
        time_quality=time_quality,
        effective_at=effective_from,
    )
    event.save()
    return binding, event


@transaction.atomic
def record_binding_status_transition(
    *, binding, to_status, actor_account, actor_display_name,
    reason, occurred_at=None, effective_at=None, time_quality="exact",
    actor_identity=None, identity_policy=None, evidence_references=None,
    actor_kind=IdentityBindingStatusEvent.ACTOR_INDIVIDUAL,
):
    """Append one validated status event; never edits the binding or prior events."""
    locked = IndividualAccountBinding.objects.select_for_update().get(pk=binding.pk)
    event = IdentityBindingStatusEvent(
        project_id=locked.project_id,
        binding=locked,
        from_status=locked.latest_recorded_status,
        to_status=to_status,
        actor_account=actor_account,
        actor_identity=actor_identity,
        actor_kind=actor_kind,
        actor_attribution_status=(
            IdentityBindingStatusEvent.ATTRIBUTION_SYSTEM if actor_kind == IdentityBindingStatusEvent.ACTOR_SYSTEM
            else IdentityBindingStatusEvent.ATTRIBUTION_IMPORTED if actor_kind == IdentityBindingStatusEvent.ACTOR_IMPORTED
            else IdentityBindingStatusEvent.ATTRIBUTION_VERIFIED_INDIVIDUAL if actor_identity is not None
            else IdentityBindingStatusEvent.ATTRIBUTION_ACCOUNT_ONLY if actor_account is not None
            else IdentityBindingStatusEvent.ATTRIBUTION_UNKNOWN
        ),
        actor_display_name=actor_display_name,
        reason=reason,
        identity_policy=identity_policy,
        evidence_references=evidence_references or [],
        occurred_at=occurred_at if occurred_at is not None else timezone.now(),
        effective_at=effective_at,
        time_quality=time_quality,
    )
    if time_quality == IndividualAccountBinding.TIME_UNKNOWN:
        event.occurred_at = None
    try:
        event.save()
    except ValidationError as exc:
        raise IdentityBindingError(str(exc)) from exc
    return event



@transaction.atomic
def record_identity_policy_registration_event(
    *, policy, to_status, actor_account, reason, occurred_at=None,
    actor_identity=None, authority_reference="", approval_reference="",
    evidence_references=None,
):
    """Append a controlled policy registration approval/dispute/withdrawal event."""
    locked = IdentityPolicyReference.objects.select_for_update().get(pk=policy.pk)
    event = IdentityPolicyRegistrationEvent(
        policy=locked,
        from_status=locked.current_registration_status,
        to_status=to_status,
        actor_account=actor_account,
        actor_identity=actor_identity,
        authority_reference=authority_reference,
        approval_reference=approval_reference,
        evidence_references=evidence_references or [],
        reason=reason,
        occurred_at=occurred_at if occurred_at is not None else timezone.now(),
    )
    try:
        event.save()
    except ValidationError as exc:
        raise IdentityBindingError(str(exc)) from exc
    return event
