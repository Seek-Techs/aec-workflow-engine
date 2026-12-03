"""Controlled creation and lifecycle services for C5-IMPL-01 identity records."""
from django.core.exceptions import ValidationError
from django.db import transaction, connection
from django.utils import timezone

from .identity import (
    IdentityBindingStatusEvent,
    IdentityTrustBootstrap,
    IdentityPolicyRegistrationEvent,
    IdentityPolicyReference,
    IndividualAccountBinding,
)


class IdentityBindingError(ValueError):
    """Raised when an identity binding cannot be safely recorded."""


def _lock_project_identity_trust(project_id):
    """Serialise bootstrap and ordinary Verified transitions for one project.

    PostgreSQL transaction-scoped advisory locks are shared across workers and
    released automatically on commit/rollback. Other database backends retain
    the documented prototype limitation and do not claim equivalent locking.
    """
    if connection.vendor == "postgresql":
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                [str(project_id)],
            )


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
    if to_status == IdentityBindingStatusEvent.STATUS_VERIFIED:
        _lock_project_identity_trust(binding.project_id)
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
    if actor_identity is not None and occurred_at is None:
        raise IdentityBindingError(
            "An individual policy lifecycle actor requires an explicit source occurrence time."
        )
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



@transaction.atomic
def bootstrap_project_trust_root(
    *,
    project_id,
    identity_display_label,
    identity_source_reference,
    account_provider,
    account_subject,
    account_user,
    bootstrap_actor_account,
    bootstrap_actor_provider,
    bootstrap_actor_subject,
    authority_basis_reference,
    bootstrap_provenance_reference,
    evidence_basis,
    occurred_at,
    effective_from=None,
    effective_until=None,
    bootstrap_actor_identity=None,
):
    """Establish exactly one initial project trust root from external evidence.

    This is a narrowly scoped root-establishment operation, not a general
    verification override. It creates an immutable bootstrap record and a
    linked Pending -> Verified event in one transaction. It does not create,
    approve or bypass registration of an identity policy.
    """
    from .identity import IndividualIdentity

    if account_user is None or bootstrap_actor_account is None:
        raise IdentityBindingError("The initial account and bootstrap actor must both be authenticated accounts.")
    _lock_project_identity_trust(project_id)
    if bootstrap_actor_identity is not None:
        raise IdentityBindingError(
            "The bootstrap actor is recorded as account-only; individual attribution cannot be established "
            "from a project-Verified binding before the one-time trust root exists."
        )
    if account_user.pk == bootstrap_actor_account.pk:
        raise IdentityBindingError("The bootstrap actor cannot attest their own account as the initial trust root.")
    if IdentityTrustBootstrap.objects.filter(project_id=project_id).exists():
        raise IdentityBindingError("This project already has its one-time trust-bootstrap record.")
    if IndividualAccountBinding.objects.filter(
        project_id=project_id,
        status_events__to_status=IdentityBindingStatusEvent.STATUS_VERIFIED,
    ).exists():
        raise IdentityBindingError("A project with an already Verified binding cannot establish another bootstrap root.")
    try:
        identity = IndividualIdentity.objects.create(
            display_label=identity_display_label,
            identity_source_reference=identity_source_reference,
            created_by=bootstrap_actor_account,
        )
        binding, _pending_event = create_pending_account_binding(
            project_id=project_id,
            individual=identity,
            account_provider=account_provider,
            account_subject=account_subject,
            account_user=account_user,
            source_reference=bootstrap_provenance_reference,
            established_by=bootstrap_actor_account,
            evidence_references=evidence_basis,
            occurred_at=occurred_at,
            effective_from=effective_from if effective_from is not None else occurred_at,
            effective_until=effective_until,
            actor_display_name=bootstrap_actor_account.get_username(),
        )
        bootstrap = IdentityTrustBootstrap(
            project_id=project_id,
            bootstrap_identity=identity,
            binding=binding,
            account_provider=account_provider,
            account_subject=account_subject,
            bootstrap_actor_account=bootstrap_actor_account,
            bootstrap_actor_identity=bootstrap_actor_identity,
            bootstrap_actor_provider=bootstrap_actor_provider,
            bootstrap_actor_subject=bootstrap_actor_subject,
            authority_basis_reference=authority_basis_reference,
            bootstrap_provenance_reference=bootstrap_provenance_reference,
            evidence_basis=evidence_basis,
            occurred_at=occurred_at,
            effective_from=effective_from if effective_from is not None else occurred_at,
            effective_until=effective_until,
        )
        bootstrap.save()
        event = IdentityBindingStatusEvent(
            project_id=project_id,
            binding=binding,
            from_status=IdentityBindingStatusEvent.STATUS_PENDING,
            to_status=IdentityBindingStatusEvent.STATUS_VERIFIED,
            actor_account=bootstrap_actor_account,
            actor_identity=bootstrap_actor_identity,
            actor_kind=IdentityBindingStatusEvent.ACTOR_INDIVIDUAL,
            actor_attribution_status=(
                IdentityBindingStatusEvent.ATTRIBUTION_VERIFIED_INDIVIDUAL
                if bootstrap_actor_identity is not None
                else IdentityBindingStatusEvent.ATTRIBUTION_ACCOUNT_ONLY
            ),
            actor_display_name=bootstrap_actor_account.get_username(),
            reason=f"Initial project trust root established under external authority basis; bootstrap {bootstrap.bootstrap_id}.",
            trust_bootstrap=bootstrap,
            evidence_references=evidence_basis,
            occurred_at=occurred_at,
            effective_at=effective_from if effective_from is not None else occurred_at,
            time_quality=IndividualAccountBinding.TIME_EXACT,
        )
        event.save()
        return bootstrap, binding, event
    except ValidationError as exc:
        raise IdentityBindingError(str(exc)) from exc
