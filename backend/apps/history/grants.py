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
