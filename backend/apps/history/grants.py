"""C5-IMPL-03 WP01/WP02 immutable grant representation."""
import hashlib, json, uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.utils import timezone
from .identity import _binding_is_verified_at

def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class GrantCreatorAttributionMixin(models.Model):
    """Immutable creator-attribution context for a grant foundation record."""
    ATTRIBUTION_VERIFIED = "verified_individual"
    ATTRIBUTION_ACCOUNT_ONLY = "account_only_unverified"
    ATTRIBUTION_UNKNOWN = "unknown"
    ATTRIBUTION_DISPUTED = "disputed"
    ATTRIBUTION_IMPORTED = "imported_source"
    ATTRIBUTION_CHOICES = [
        (ATTRIBUTION_VERIFIED, "Verified individual"),
        (ATTRIBUTION_ACCOUNT_ONLY, "Account only; individual unverified"),
        (ATTRIBUTION_UNKNOWN, "Unknown"),
        (ATTRIBUTION_DISPUTED, "Disputed"),
        (ATTRIBUTION_IMPORTED, "Imported source"),
    ]

    creator_identity = models.ForeignKey(
        "history.IndividualIdentity", on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    creator_account_binding = models.ForeignKey(
        "history.IndividualAccountBinding", on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    creator_binding_status_event = models.ForeignKey(
        "history.IdentityBindingStatusEvent", on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    creator_attribution_status = models.CharField(
        max_length=32, choices=ATTRIBUTION_CHOICES, default=ATTRIBUTION_ACCOUNT_ONLY
    )

    class Meta:
        abstract = True

    def clean(self):
        super().clean()
        status = self.creator_attribution_status
        identity = self.creator_identity if self.creator_identity_id else None
        binding = self.creator_account_binding if self.creator_account_binding_id else None
        event = self.creator_binding_status_event if self.creator_binding_status_event_id else None

        if status == self.ATTRIBUTION_VERIFIED:
            if not (identity and binding and event):
                raise ValidationError("Verified creator attribution requires an individual, exact account binding and status event.")
            if binding.project_id != self.project_id or binding.individual_id != identity.individual_id:
                raise ValidationError("Verified creator identity and account binding must match the grant project and individual.")
            if binding.account_user_id != self.created_by_id:
                raise ValidationError("Creator account binding must identify the authenticated creating account.")
            if event.binding_id != binding.binding_id or event.to_status != "verified":
                raise ValidationError("Creator status event must be the exact Verified event for the selected binding.")
            latest = binding.status_events.order_by("-event_sequence").first()
            if latest is None or latest.event_id != event.event_id:
                raise ValidationError("Verified creator attribution must reference the latest recorded binding status at record creation.")
            if not _binding_is_verified_at(binding, timezone.now()):
                raise ValidationError("The creator binding does not establish Verified identity attribution at record creation.")
        elif status == self.ATTRIBUTION_DISPUTED:
            if identity is not None or binding is None or event is None:
                raise ValidationError("Disputed creator attribution must preserve the disputed binding without asserting an individual.")
            if binding.project_id != self.project_id or binding.account_user_id != self.created_by_id:
                raise ValidationError("Disputed creator binding must match the grant project and authenticated account.")
            if event.binding_id != binding.binding_id or event.to_status != "disputed":
                raise ValidationError("Disputed creator attribution must reference the exact Disputed status event.")
            latest = binding.status_events.order_by("-event_sequence").first()
            if latest is None or latest.event_id != event.event_id:
                raise ValidationError("Disputed creator attribution must reference the latest recorded binding status.")
        elif status == self.ATTRIBUTION_ACCOUNT_ONLY:
            if identity is not None:
                raise ValidationError("Account-only creator attribution cannot assert a stable individual identity.")
            if binding is not None:
                if binding.project_id != self.project_id or binding.account_user_id != self.created_by_id or event is None:
                    raise ValidationError("Unverified creator binding must match the project/account and preserve its exact status event.")
                if event.binding_id != binding.binding_id or event.to_status not in {"pending", "revoked"}:
                    raise ValidationError("Account-only creator attribution must reference a Pending or Revoked binding event.")
                latest = binding.status_events.order_by("-event_sequence").first()
                if latest is None or latest.event_id != event.event_id:
                    raise ValidationError("Account-only creator attribution must reference the latest recorded binding status.")
            elif event is not None:
                raise ValidationError("A creator status event cannot be supplied without its account binding.")
        elif status in {self.ATTRIBUTION_UNKNOWN, self.ATTRIBUTION_IMPORTED}:
            if identity is not None or binding is not None or event is not None:
                raise ValidationError("Unknown/imported creator attribution cannot assert an unverified identity or binding.")
        else:
            raise ValidationError("Unsupported creator attribution status.")

class ScopeSchemaVersion(GrantCreatorAttributionMixin, models.Model):
    version_id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    schema_id=models.UUIDField(default=uuid.uuid4,editable=False,db_index=True)
    project_id=models.UUIDField(db_index=True)
    schema_code=models.CharField(max_length=100)
    version_label=models.CharField(max_length=80)
    definition=models.JSONField()
    comparison_semantics_version=models.CharField(max_length=80)
    canonical_sha256=models.CharField(max_length=64,editable=False)
    source_reference=models.TextField()
    created_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="created_scope_schema_versions")
    recorded_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=["schema_code","version_label","version_id"]
        constraints=[
            models.UniqueConstraint(fields=["project_id","schema_id","version_label"],name="c503_scope_schema_ver_uniq"),
            models.UniqueConstraint(fields=["project_id","schema_code","version_label"],name="c503_scope_schema_code_ver_uniq")]
    def clean(self):
        super().clean()
        if not self.schema_code.strip() or not self.version_label.strip() or not self.source_reference.strip() or not self.comparison_semantics_version.strip():
            raise ValidationError("Schema code, version, semantics version and provenance are required.")
        if not isinstance(self.definition,dict) or not isinstance(self.definition.get("dimensions"),list) or not self.definition["dimensions"]:
            raise ValidationError({"definition":"A schema must declare a non-empty dimensions list."})
        seen=set()
        for d in self.definition["dimensions"]:
            if not isinstance(d,dict) or not {"code","value_type","operators"}<=set(d):
                raise ValidationError({"definition":"Each dimension requires code, value_type and operators."})
            code=d["code"]
            if not isinstance(code,str) or not code.strip() or code in seen:
                raise ValidationError({"definition":"Dimension codes must be non-empty and unique."})
            seen.add(code)
            if not isinstance(d["value_type"],str) or d["value_type"] not in {"string","integer","decimal","boolean","date","datetime","uuid","json"}:
                raise ValidationError({"definition":f"Unsupported value type for {code}."})
            if not isinstance(d["operators"],list) or not d["operators"] or not all(isinstance(x,str) and x for x in d["operators"]):
                raise ValidationError({"definition":f"Explicit operators required for {code}."})
        digest=hashlib.sha256(_canonical(self.definition).encode()).hexdigest()
        if self.canonical_sha256 and self.canonical_sha256!=digest:
            raise ValidationError({"canonical_sha256":"Canonical schema digest mismatch."})
    def save(self,*args,**kwargs):
        if not self._state.adding: raise ValidationError("ScopeSchemaVersion is immutable; create a new version.")
        self.canonical_sha256=hashlib.sha256(_canonical(self.definition).encode()).hexdigest()
        self.full_clean()
        return super().save(*args,**kwargs)
    def delete(self,*args,**kwargs): raise ValidationError("Scope schema versions cannot be deleted.")

class ApprovalAuthority(GrantCreatorAttributionMixin, models.Model):
    authority_id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    project_id=models.UUIDField(db_index=True)
    grant_reference=models.CharField(max_length=160,blank=True)
    created_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="created_approval_authorities")
    recorded_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=["recorded_at","authority_id"]
        constraints=[models.UniqueConstraint(fields=["project_id","grant_reference"],condition=~models.Q(grant_reference=""),name="c503_authority_ref_project_uniq")]
    def clean(self):
        super().clean()

    def save(self,*args,**kwargs):
        if not self._state.adding: raise ValidationError("ApprovalAuthority identity is stable; create a revision.")
        self.full_clean()
        return super().save(*args,**kwargs)
    def delete(self,*args,**kwargs): raise ValidationError("ApprovalAuthority identities cannot be deleted.")

class ApprovalAuthorityRevision(GrantCreatorAttributionMixin, models.Model):
    PRECISION_CHOICES=[("date","Date"),("datetime","Date-time"),("unknown","Unknown")]
    BOUNDARY_CHOICES=[("inclusive","Inclusive"),("exclusive","Exclusive"),("unresolved","Unresolved")]
    revision_id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    authority=models.ForeignKey(ApprovalAuthority,on_delete=models.PROTECT,related_name="revisions")
    project_id=models.UUIDField(db_index=True)
    revision_label=models.CharField(max_length=80)
    predecessor=models.ForeignKey("self",on_delete=models.PROTECT,null=True,blank=True,related_name="successor")
    correction_reason=models.TextField(blank=True)
    permitted_action=models.JSONField()
    matter_conditions=models.JSONField(default=dict,blank=True)
    subject_conditions=models.JSONField(default=dict,blank=True)
    limits_conditions=models.JSONField(default=dict,blank=True)
    delegation_permission_stated=models.BooleanField(null=True,blank=True)
    issuer_name=models.CharField(max_length=255)
    issuer_organisation_id=models.UUIDField(null=True,blank=True)
    issuer_identity_reference=models.TextField(blank=True)
    source_document_version=models.ForeignKey("history.DocumentVersion",on_delete=models.PROTECT,null=True,blank=True,related_name="authority_grant_revisions")
    external_instrument_identity=models.CharField(max_length=255,blank=True)
    source_reference=models.TextField()
    source_location=models.JSONField()
    source_wording=models.TextField(blank=True)
    validity_start_source=models.CharField(max_length=120,blank=True)
    validity_end_source=models.CharField(max_length=120,blank=True)
    validity_precision=models.CharField(max_length=16,choices=PRECISION_CHOICES,default="unknown")
    validity_timezone=models.CharField(max_length=80,blank=True)
    validity_start_boundary=models.CharField(max_length=16,choices=BOUNDARY_CHOICES,default="unresolved")
    validity_end_boundary=models.CharField(max_length=16,choices=BOUNDARY_CHOICES,default="unresolved")
    validity_interpretation_reference=models.TextField(blank=True)
    validity_unresolved_conditions=models.JSONField(default=list,blank=True)
    scope_schema_version=models.ForeignKey(ScopeSchemaVersion,on_delete=models.PROTECT,null=True,blank=True,related_name="grant_revisions")
    created_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="created_authority_grant_revisions")
    occurred_at=models.DateTimeField(null=True,blank=True)
    recorded_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=["recorded_at","revision_id"]
        constraints=[
            models.UniqueConstraint(fields=["authority","revision_label"],name="c503_authority_revision_label_uniq"),
            models.UniqueConstraint(fields=["predecessor"],condition=models.Q(predecessor__isnull=False),name="c503_authority_revision_successor_uniq")]
    def clean(self):
        super().clean()
        if not self.revision_label.strip() or not self.issuer_name.strip(): raise ValidationError("Revision label and issuer assertion are required.")
        if not isinstance(self.permitted_action,dict) or not self.permitted_action: raise ValidationError({"permitted_action":"A non-empty structured action is required."})
        for f in ("matter_conditions","subject_conditions","limits_conditions","source_location"):
            if not isinstance(getattr(self,f),dict): raise ValidationError({f:"Must be a JSON object."})
        if not self.source_reference.strip() or not self.source_location: raise ValidationError("Source provenance and exact location are required.")
        if bool(self.source_document_version_id)==bool(self.external_instrument_identity.strip()):
            raise ValidationError("Identify exactly one registered DocumentVersion or external instrument.")
        if self.source_document_version_id and self.source_document_version.project_id!=self.project_id: raise ValidationError("Source DocumentVersion must share project.")
        if self.scope_schema_version_id and self.scope_schema_version.project_id!=self.project_id: raise ValidationError("Pinned schema must share project.")
        if self.authority_id and self.authority.project_id!=self.project_id: raise ValidationError("Revision and grant identity must share project.")
        if self.predecessor_id:
            p=self.predecessor
            if p.authority_id!=self.authority_id or p.project_id!=self.project_id: raise ValidationError("Predecessor must belong to same grant and project.")
            if not self.correction_reason.strip(): raise ValidationError("Revision predecessor requires a correction/revision reason.")
            cursor=p; seen={self.pk}
            while cursor:
                if cursor.pk in seen: raise ValidationError("Revision lineage must be acyclic.")
                seen.add(cursor.pk); cursor=cursor.predecessor
    def save(self,*args,**kwargs):
        if not self._state.adding: raise ValidationError("Grant revisions are immutable; create a new revision.")
        with transaction.atomic():
            self.full_clean()
            return super().save(*args,**kwargs)
    def delete(self,*args,**kwargs): raise ValidationError("Grant revisions cannot be deleted.")


class ApprovalAuthorityHolderBasis(GrantCreatorAttributionMixin, models.Model):
    """One explicit alternative basis; a combined row is conjunctive."""
    BASIS_NAMED="named_individual"
    BASIS_ROLE="role"
    BASIS_COMBINED="individual_and_role"
    BASIS_CHOICES=[(BASIS_NAMED,"Named individual"),(BASIS_ROLE,"Role"),(BASIS_COMBINED,"Named individual acting in role")]
    basis_id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    revision=models.ForeignKey(ApprovalAuthorityRevision,on_delete=models.PROTECT,related_name="holder_bases")
    basis_type=models.CharField(max_length=24,choices=BASIS_CHOICES)
    named_individual=models.ForeignKey("history.IndividualIdentity",on_delete=models.PROTECT,null=True,blank=True,related_name="authority_holder_bases")
    role_occupancy=models.ForeignKey("history.RoleOccupancy",on_delete=models.PROTECT,null=True,blank=True,related_name="authority_holder_bases")
    role_reference=models.CharField(max_length=160,blank=True)
    organisation_id=models.UUIDField(null=True,blank=True)
    source_reference=models.TextField()
    source_wording=models.TextField(blank=True)
    basis_fingerprint=models.CharField(max_length=64,editable=False)
    created_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="created_authority_holder_bases")
    recorded_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=["recorded_at","basis_id"]
        constraints=[models.UniqueConstraint(fields=["revision","basis_fingerprint"],name="c503_holder_basis_fingerprint_uniq")]
    def clean(self):
        super().clean()
        if not self.source_reference.strip(): raise ValidationError("Each holder-basis alternative requires its source provenance.")
        if self.basis_type==self.BASIS_NAMED and (not self.named_individual_id or self.role_occupancy_id or self.role_reference):
            raise ValidationError("Named-individual basis requires only an exact IndividualIdentity.")
        if self.basis_type==self.BASIS_ROLE and (self.named_individual_id or not self.role_occupancy_id):
            raise ValidationError("Role basis requires an exact historical RoleOccupancy reference and no named individual.")
        if self.basis_type==self.BASIS_COMBINED and (not self.named_individual_id or not self.role_occupancy_id):
            raise ValidationError("Combined basis requires an exact named individual and historical RoleOccupancy reference.")
        if self.role_occupancy_id:
            if self.role_occupancy.project_id!=self.revision.project_id: raise ValidationError("Role occupancy must share the grant project.")
            if self.basis_type==self.BASIS_COMBINED and self.role_occupancy.individual_id!=self.named_individual_id:
                raise ValidationError("Combined basis must identify the same individual as the role occupant.")
    def save(self,*args,**kwargs):
        if not self._state.adding: raise ValidationError("Holder-basis records are immutable; create a new grant revision.")
        payload={"basis_type":self.basis_type,"named_individual":str(self.named_individual_id or ""),"role_occupancy":str(self.role_occupancy_id or ""),"role_reference":self.role_reference,"organisation_id":str(self.organisation_id or ""),"source_reference":self.source_reference,"source_wording":self.source_wording}
        self.basis_fingerprint=hashlib.sha256(_canonical(payload).encode()).hexdigest()
        self.full_clean()
        return super().save(*args,**kwargs)
    def delete(self,*args,**kwargs): raise ValidationError("Holder-basis records cannot be deleted.")


# C5-IMPL-03 WP03 — typed scope and unresolved source traceability.
import re as _re
from datetime import date as _date, datetime as _datetime
from decimal import Decimal as _Decimal, InvalidOperation as _InvalidOperation


WP03_SOURCE_FIELDS = {
    "permitted_action", "matter_conditions", "subject_conditions", "limits_conditions",
}
WP03_DECIMAL_RE = _re.compile(r"-?(0|[1-9][0-9]*)(\.[0-9]*[1-9])?\Z")


def resolve_scope_json_pointer(document, pointer):
    """Resolve an RFC 6901 pointer against one immutable JSON value."""
    if pointer is None or not isinstance(pointer, str):
        raise ValidationError("A non-NULL RFC 6901 JSON Pointer is required.")
    if pointer == "":
        return document
    if not pointer.startswith("/"):
        raise ValidationError("A non-empty JSON Pointer must begin with '/'.")
    current = document
    for raw_token in pointer[1:].split("/"):
        token_chars = []
        index = 0
        while index < len(raw_token):
            char = raw_token[index]
            if char != "~":
                token_chars.append(char)
                index += 1
                continue
            if index + 1 >= len(raw_token) or raw_token[index + 1] not in {"0", "1"}:
                raise ValidationError("JSON Pointer contains an invalid escape token.")
            token_chars.append("~" if raw_token[index + 1] == "0" else "/")
            index += 2
        token = "".join(token_chars)
        if isinstance(current, dict):
            if token not in current:
                raise ValidationError("JSON Pointer does not identify an existing object member.")
            current = current[token]
        elif isinstance(current, list):
            if not _re.fullmatch(r"(0|[1-9][0-9]*)", token):
                raise ValidationError("JSON Pointer array indexes must be canonical non-negative integers.")
            array_index = int(token)
            if array_index >= len(current):
                raise ValidationError("JSON Pointer array index is outside the source array.")
            current = current[array_index]
        else:
            raise ValidationError("JSON Pointer cannot traverse a scalar JSON value.")
    return current


def _source_field_value(revision, field_name):
    if field_name not in WP03_SOURCE_FIELDS:
        raise ValidationError({"source_field_name": "Unsupported WP02 source field."})
    return getattr(revision, field_name)


def _validate_scope_value(value_type, value, dimension):
    """Validate a schema-defined value without lossy coercion."""
    if value_type == "string":
        valid = isinstance(value, str)
    elif value_type == "integer":
        valid = isinstance(value, int) and not isinstance(value, bool)
    elif value_type == "decimal":
        valid = isinstance(value, str) and bool(WP03_DECIMAL_RE.fullmatch(value))
        if valid:
            try:
                number = _Decimal(value)
                valid = not (value == "-0" or (number == 0 and value.startswith("-")))
                digits = len(number.as_tuple().digits)
                scale = max(-number.as_tuple().exponent, 0)
                precision_limit = dimension.get("precision")
                scale_limit = dimension.get("scale")
                if precision_limit is not None and digits > int(precision_limit):
                    valid = False
                if scale_limit is not None and scale > int(scale_limit):
                    valid = False
            except (_InvalidOperation, ValueError, TypeError):
                valid = False
    elif value_type == "boolean":
        valid = isinstance(value, bool)
    elif value_type == "date":
        valid = isinstance(value, str)
        if valid:
            try:
                _date.fromisoformat(value)
            except ValueError:
                valid = False
    elif value_type == "datetime":
        valid = isinstance(value, str)
        if valid:
            try:
                parsed = _datetime.fromisoformat(value.replace("Z", "+00:00"))
                valid = parsed.tzinfo is not None and parsed.utcoffset() is not None
            except ValueError:
                valid = False
    elif value_type == "uuid":
        valid = isinstance(value, str)
        if valid:
            try:
                uuid.UUID(value)
            except (ValueError, AttributeError):
                valid = False
    elif value_type == "json":
        valid = True
    else:
        valid = False
    if not valid:
        raise ValidationError({"typed_value": f"Value does not satisfy the pinned schema type {value_type!r}."})


class ApprovalAuthorityScope(GrantCreatorAttributionMixin, models.Model):
    """One immutable operative typed-scope dimension for an exact grant revision."""
    scope_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    revision = models.ForeignKey(
        ApprovalAuthorityRevision, on_delete=models.PROTECT, related_name="typed_scopes"
    )
    schema_version = models.ForeignKey(
        ScopeSchemaVersion, on_delete=models.PROTECT, related_name="typed_scope_rows"
    )
    dimension_code = models.CharField(max_length=100)
    typed_value = models.JSONField()
    comparison_operator = models.CharField(max_length=40)
    subject_reference = models.TextField(blank=True)
    source_wording = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_approval_authority_scopes"
    )
    occurred_at = models.DateTimeField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["recorded_at", "scope_id"]
        indexes = [
            models.Index(fields=["project_id", "revision"], name="c503_scope_proj_rev_idx"),
            models.Index(fields=["revision", "dimension_code"], name="c503_scope_dim_idx"),
        ]

    def clean(self):
        super().clean()
        if not self.revision_id or not self.schema_version_id:
            return
        if self.project_id != self.revision.project_id or self.project_id != self.schema_version.project_id:
            raise ValidationError("Typed scope, grant revision and schema version must share one project.")
        if self.revision.scope_schema_version_id != self.schema_version_id:
            raise ValidationError("Typed scope must use the exact schema version pinned to its parent revision.")
        dimensions = [
            item for item in self.schema_version.definition.get("dimensions", [])
            if item.get("code") == self.dimension_code
        ]
        if len(dimensions) != 1:
            raise ValidationError({"dimension_code": "Dimension must exist exactly once in the pinned schema."})
        dimension = dimensions[0]
        if self.comparison_operator not in dimension.get("operators", []):
            raise ValidationError({"comparison_operator": "Operator is not permitted by the pinned schema dimension."})
        _validate_scope_value(dimension.get("value_type"), self.typed_value, dimension)
        if dimension.get("subject_reference_required") and not self.subject_reference.strip():
            raise ValidationError({"subject_reference": "This pinned dimension requires a subject reference."})

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Typed scope rows are immutable; record a new grant revision.")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Typed scope rows cannot be deleted.")


class UnresolvedScopeAssertion(GrantCreatorAttributionMixin, models.Model):
    """Immutable valid source assertion not currently represented as operative typed scope."""
    assertion_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    revision = models.ForeignKey(
        ApprovalAuthorityRevision, on_delete=models.PROTECT, related_name="unresolved_scope_assertions"
    )
    disputed_scope = models.ForeignKey(
        ApprovalAuthorityScope, on_delete=models.PROTECT, null=True, blank=True,
        related_name="disputed_source_assertions",
    )
    source_field_name = models.CharField(max_length=40)
    source_json_pointer = models.TextField(blank=True)
    original_wording = models.TextField(blank=True)
    reason = models.TextField()
    source_reference = models.TextField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_unresolved_scope_assertions"
    )
    occurred_at = models.DateTimeField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["recorded_at", "assertion_id"]
        indexes = [
            models.Index(fields=["project_id", "revision"], name="c503_assert_proj_rev_idx"),
            models.Index(fields=["revision", "source_field_name"], name="c503_assert_source_idx"),
        ]

    def clean(self):
        super().clean()
        if not self.revision_id:
            return
        if self.project_id != self.revision.project_id:
            raise ValidationError("Unresolved assertion and grant revision must share one project.")
        if self.source_field_name not in WP03_SOURCE_FIELDS:
            raise ValidationError({"source_field_name": "Only the four immutable WP02 source fields are permitted."})
        if self.source_json_pointer is None:
            raise ValidationError({"source_json_pointer": "A non-NULL field-relative JSON Pointer is required."})
        if not self.reason.strip() or not self.source_reference.strip():
            raise ValidationError("Unresolved assertion reason and provenance are required.")
        source_value = _source_field_value(self.revision, self.source_field_name)
        resolve_scope_json_pointer(source_value, self.source_json_pointer)
        if self.disputed_scope_id:
            if self.disputed_scope.project_id != self.project_id or self.disputed_scope.revision_id != self.revision_id:
                raise ValidationError("Disputed scope must belong to the same exact grant revision and project.")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Unresolved source assertions are immutable.")
        self.full_clean()
        return super().save(*args, **kwargs)

    @property
    def latest_resolution(self):
        return self.resolutions.order_by("-sequence_no").first()

    @property
    def current_materiality_outcome(self):
        latest = self.latest_resolution
        return (
            latest.materiality_outcome
            if latest is not None
            else UnresolvedScopeAssertionResolution.MATERIALITY_UNASSESSED
        )

    @property
    def is_blocking_unresolved_assertion(self):
        latest = self.latest_resolution
        if latest is None:
            return True
        if latest.disposition_code == UnresolvedScopeAssertionResolution.DISPOSITION_UNRESOLVED:
            return True
        return latest.materiality_outcome in {
            UnresolvedScopeAssertionResolution.MATERIALITY_MATERIAL,
            UnresolvedScopeAssertionResolution.MATERIALITY_UNASSESSED,
        }

    def delete(self, *args, **kwargs):
        raise ValidationError("Unresolved source assertions cannot be deleted.")


class UnresolvedScopeAssertionResolution(models.Model):
    """Append-only, attributable disposition in one assertion-specific resolution chain."""
    DISPOSITION_TYPED = "typed_scope_recorded"
    DISPOSITION_NOT_SCOPE = "confirmed_not_scope"
    DISPOSITION_WITHDRAWN = "source_withdrawn"
    DISPOSITION_UNRESOLVED = "unable_to_resolve"
    DISPOSITION_CHOICES = [
        (DISPOSITION_TYPED, "Typed scope recorded"),
        (DISPOSITION_NOT_SCOPE, "Confirmed not scope"),
        (DISPOSITION_WITHDRAWN, "Source withdrawn"),
        (DISPOSITION_UNRESOLVED, "Unable to resolve"),
    ]
    MATERIALITY_NOT_APPLICABLE = "not_applicable"
    MATERIALITY_UNASSESSED = "unassessed"
    MATERIALITY_MATERIAL = "material"
    MATERIALITY_NON_MATERIAL = "non_material"
    MATERIALITY_CHOICES = [
        (MATERIALITY_NOT_APPLICABLE, "Not applicable"),
        (MATERIALITY_UNASSESSED, "Unassessed"),
        (MATERIALITY_MATERIAL, "Material"),
        (MATERIALITY_NON_MATERIAL, "Non-material"),
    ]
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
        (TIME_EXACT, "Exact"), (TIME_APPROXIMATE, "Approximate"),
        (TIME_DATE_ONLY, "Date only"), (TIME_UNKNOWN, "Unknown"),
    ]

    resolution_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    assertion = models.ForeignKey(
        UnresolvedScopeAssertion, on_delete=models.PROTECT, related_name="resolutions"
    )
    sequence_no = models.PositiveIntegerField()
    supersedes_resolution = models.ForeignKey(
        "self", on_delete=models.PROTECT, null=True, blank=True, related_name="successor"
    )
    disposition_code = models.CharField(max_length=32, choices=DISPOSITION_CHOICES)
    materiality_outcome = models.CharField(max_length=20, choices=MATERIALITY_CHOICES)
    reason = models.TextField()
    source_reference = models.TextField()
    resulting_scope = models.ForeignKey(
        ApprovalAuthorityScope, on_delete=models.PROTECT, null=True, blank=True,
        related_name="source_assertion_resolutions",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    actor_kind = models.CharField(max_length=16, choices=ACTOR_KIND_CHOICES, default=ACTOR_INDIVIDUAL)
    actor_display_name = models.CharField(max_length=255)
    actor_organisation_id = models.UUIDField(null=True, blank=True)
    occurred_at = models.DateTimeField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
    time_quality = models.CharField(max_length=16, choices=TIME_QUALITY_CHOICES, default=TIME_EXACT)
    effective_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["assertion", "sequence_no", "resolution_id"]
        constraints = [
            models.UniqueConstraint(fields=["assertion", "sequence_no"], name="c503_scope_res_seq_uniq"),
            models.UniqueConstraint(
                fields=["assertion"],
                condition=models.Q(supersedes_resolution__isnull=True),
                name="c503_scope_res_root_uniq",
            ),
            models.UniqueConstraint(
                fields=["supersedes_resolution"],
                condition=models.Q(supersedes_resolution__isnull=False),
                name="c503_scope_res_successor_uniq",
            ),
            models.CheckConstraint(condition=models.Q(sequence_no__gte=1), name="c503_scope_res_seq_pos"),
        ]
        indexes = [models.Index(fields=["project_id", "assertion"], name="c503_res_proj_assert_idx")]

    def clean(self):
        super().clean()
        if not self.assertion_id:
            return
        if self.project_id != self.assertion.project_id:
            raise ValidationError("Resolution and unresolved assertion must share one project.")
        if not self.reason.strip() or not self.source_reference.strip():
            raise ValidationError("Resolution reason and source reference are required.")
        if self.actor_kind == self.ACTOR_INDIVIDUAL and not self.actor_id:
            raise ValidationError("Individual resolution attribution requires an actor account.")
        if not self.actor_display_name.strip():
            raise ValidationError("Resolution actor/source display attribution is required.")
        if self.time_quality == self.TIME_UNKNOWN and self.occurred_at is not None:
            raise ValidationError("Unknown occurrence time cannot carry a precise timestamp.")
        if self.time_quality != self.TIME_UNKNOWN and self.occurred_at is None:
            raise ValidationError("Missing occurrence time must be marked unknown.")
        if self.materiality_outcome in {self.MATERIALITY_MATERIAL, self.MATERIALITY_NON_MATERIAL} and not self.reason.strip():
            raise ValidationError("Materiality decisions require an attributable reason.")
        if self.disposition_code == self.DISPOSITION_TYPED:
            if not self.resulting_scope_id:
                raise ValidationError("typed_scope_recorded requires a resulting typed-scope row.")
            scope = self.resulting_scope
            if scope.project_id != self.project_id or scope.revision_id != self.assertion.revision_id:
                raise ValidationError("Resulting scope must belong to the assertion's exact revision and project.")
            matching_mapping = ApprovalAuthorityScopeSourceMapping.objects.filter(
                revision_id=self.assertion.revision_id,
                source_field_name=self.assertion.source_field_name,
                source_json_pointer=self.assertion.source_json_pointer,
                target_scope_id=self.resulting_scope_id,
            ).exists()
            if not matching_mapping:
                raise ValidationError("typed_scope_recorded requires a matching source-mapping edge.")
        elif self.resulting_scope_id:
            raise ValidationError("Only typed_scope_recorded may reference a resulting scope.")
        if self.sequence_no == 1:
            if self.supersedes_resolution_id:
                raise ValidationError("The first resolution must not have a predecessor.")
        else:
            if not self.supersedes_resolution_id:
                raise ValidationError("Every later resolution must identify its predecessor.")
            previous = self.supersedes_resolution
            if previous.assertion_id != self.assertion_id or previous.sequence_no != self.sequence_no - 1:
                raise ValidationError("Resolution chain must be contiguous and remain on one assertion.")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Resolution records are immutable; append a later resolution.")
        from django.db import transaction
        with transaction.atomic():
            locked = UnresolvedScopeAssertion.objects.select_for_update().get(pk=self.assertion_id)
            latest = locked.resolutions.order_by("-sequence_no").first()
            if latest is None:
                if self.sequence_no != 1 or self.supersedes_resolution_id:
                    raise ValidationError("The first resolution must start at sequence 1 without a predecessor.")
            elif self.sequence_no != latest.sequence_no + 1 or self.supersedes_resolution_id != latest.resolution_id:
                raise ValidationError("A resolution must append to the latest recorded assertion resolution.")
            self.full_clean()
            return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Resolution history cannot be deleted.")


class ApprovalAuthorityScopeSourceMapping(GrantCreatorAttributionMixin, models.Model):
    """One immutable edge from an exact WP02 source pointer to one typed scope row."""
    mapping_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    revision = models.ForeignKey(
        ApprovalAuthorityRevision, on_delete=models.PROTECT, related_name="scope_source_mappings"
    )
    source_field_name = models.CharField(max_length=40)
    source_json_pointer = models.TextField(blank=True)
    target_scope = models.ForeignKey(
        ApprovalAuthorityScope, on_delete=models.PROTECT, related_name="source_mappings"
    )
    mapping_reason = models.TextField()
    source_reference = models.TextField()
    supersedes_mapping = models.ForeignKey(
        "self", on_delete=models.PROTECT, null=True, blank=True, related_name="superseding_mapping"
    )
    correction_reason = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_scope_source_mappings"
    )
    occurred_at = models.DateTimeField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["recorded_at", "mapping_id"]
        constraints = [
            models.UniqueConstraint(
                fields=["revision", "source_field_name", "source_json_pointer", "target_scope"],
                name="c503_scope_map_edge_uniq",
            ),
            models.UniqueConstraint(
                fields=["supersedes_mapping"],
                condition=models.Q(supersedes_mapping__isnull=False),
                name="c503_scope_map_successor_uniq",
            ),
        ]
        indexes = [
            models.Index(fields=["project_id", "revision"], name="c503_map_proj_rev_idx"),
            models.Index(fields=["revision", "source_field_name"], name="c503_map_source_idx"),
        ]

    def clean(self):
        super().clean()
        if not self.revision_id or not self.target_scope_id:
            return
        if self.project_id != self.revision.project_id or self.project_id != self.target_scope.project_id:
            raise ValidationError("Mapping, revision and target scope must share one project.")
        if self.target_scope.revision_id != self.revision_id:
            raise ValidationError("Mapping target scope must belong to the exact source grant revision.")
        if self.source_field_name not in WP03_SOURCE_FIELDS:
            raise ValidationError({"source_field_name": "Unsupported WP02 source field."})
        resolve_scope_json_pointer(_source_field_value(self.revision, self.source_field_name), self.source_json_pointer)
        if not self.mapping_reason.strip() or not self.source_reference.strip():
            raise ValidationError("Mapping rationale and source provenance are required.")
        if self.supersedes_mapping_id:
            prior = self.supersedes_mapping
            if prior.project_id != self.project_id or prior.revision_id != self.revision_id:
                raise ValidationError("A mapping correction must remain within the same revision and project.")
            if not self.correction_reason.strip():
                raise ValidationError("A superseding mapping requires a correction reason.")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Source-mapping edges are immutable.")
        self.full_clean()
        return super().save(*args, **kwargs)

    @property
    def effective_mapping_reason(self):
        latest = self.metadata_corrections.order_by("-correction_sequence").first()
        return latest.corrected_mapping_reason if latest is not None else self.mapping_reason

    @property
    def effective_source_reference(self):
        latest = self.metadata_corrections.order_by("-correction_sequence").first()
        return latest.corrected_source_reference if latest is not None else self.source_reference

    def delete(self, *args, **kwargs):
        raise ValidationError("Source-mapping edges cannot be deleted.")


class ApprovalAuthorityScopeSourceMappingCorrection(models.Model):
    """Append-only metadata correction for an unchanged mapping edge key."""
    ACTOR_INDIVIDUAL = "individual"
    ACTOR_SYSTEM = "system"
    ACTOR_IMPORTED = "imported"
    ACTOR_KIND_CHOICES = [
        (ACTOR_INDIVIDUAL, "Individual"), (ACTOR_SYSTEM, "System process"),
        (ACTOR_IMPORTED, "Imported source"),
    ]
    TIME_EXACT = "exact"
    TIME_APPROXIMATE = "approximate"
    TIME_DATE_ONLY = "date_only"
    TIME_UNKNOWN = "unknown"
    TIME_QUALITY_CHOICES = [
        (TIME_EXACT, "Exact"), (TIME_APPROXIMATE, "Approximate"),
        (TIME_DATE_ONLY, "Date only"), (TIME_UNKNOWN, "Unknown"),
    ]
    correction_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.UUIDField(db_index=True)
    mapping = models.ForeignKey(
        ApprovalAuthorityScopeSourceMapping, on_delete=models.PROTECT, related_name="metadata_corrections"
    )
    correction_sequence = models.PositiveIntegerField()
    corrected_mapping_reason = models.TextField()
    corrected_source_reference = models.TextField()
    correction_reason = models.TextField()
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    actor_kind = models.CharField(max_length=16, choices=ACTOR_KIND_CHOICES, default=ACTOR_INDIVIDUAL)
    actor_display_name = models.CharField(max_length=255)
    actor_organisation_id = models.UUIDField(null=True, blank=True)
    occurred_at = models.DateTimeField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
    time_quality = models.CharField(max_length=16, choices=TIME_QUALITY_CHOICES, default=TIME_EXACT)

    class Meta:
        ordering = ["mapping", "correction_sequence"]
        constraints = [
            models.UniqueConstraint(fields=["mapping", "correction_sequence"], name="c503_scope_map_corr_seq_uniq"),
            models.CheckConstraint(condition=models.Q(correction_sequence__gte=1), name="c503_scope_map_corr_pos"),
        ]

    def clean(self):
        super().clean()
        if self.mapping_id and self.project_id != self.mapping.project_id:
            raise ValidationError("Mapping correction and mapping must share one project.")
        if not self.corrected_mapping_reason.strip() or not self.corrected_source_reference.strip() or not self.correction_reason.strip():
            raise ValidationError("Mapping correction requires complete corrected metadata and a reason.")
        if self.actor_kind == self.ACTOR_INDIVIDUAL and not self.actor_id:
            raise ValidationError("Individual mapping-correction attribution requires an actor account.")
        if not self.actor_display_name.strip():
            raise ValidationError("Mapping-correction actor/source display attribution is required.")
        if self.time_quality == self.TIME_UNKNOWN and self.occurred_at is not None:
            raise ValidationError("Unknown occurrence time cannot carry a precise timestamp.")
        if self.time_quality != self.TIME_UNKNOWN and self.occurred_at is None:
            raise ValidationError("Missing occurrence time must be marked unknown.")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("Mapping-correction history is immutable.")
        from django.db import transaction
        with transaction.atomic():
            locked = ApprovalAuthorityScopeSourceMapping.objects.select_for_update().get(pk=self.mapping_id)
            latest = locked.metadata_corrections.order_by("-correction_sequence").first()
            expected = 1 if latest is None else latest.correction_sequence + 1
            if self.correction_sequence != expected:
                raise ValidationError("Mapping-correction sequence must append to the latest correction.")
            self.full_clean()
            return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Mapping-correction history cannot be deleted.")
