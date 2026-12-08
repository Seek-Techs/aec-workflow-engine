import uuid
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.db import DatabaseError, transaction
from apps.history.grants import ApprovalAuthority, ApprovalAuthorityHolderBasis, ApprovalAuthorityRevision, ScopeSchemaVersion
from apps.history.identity import IndividualIdentity
from apps.history.membership import RoleOccupancy

class C503WP01WP02Tests(TestCase):
 def setUp(self):
  self.user=get_user_model().objects.create_user(username="c503-test")
  self.project=uuid.uuid4()
  self.person=IndividualIdentity.objects.create(display_label="ILLUSTRATIVE: Engineer A",identity_source_reference="ILLUSTRATIVE: identity A",created_by=self.user)
 def schema(self,**kw):
  v=dict(project_id=self.project,schema_code="AUTH_SCOPE",version_label="1.0",definition={"dimensions":[{"code":"work_package","value_type":"string","operators":["eq","in"]}]},comparison_semantics_version="1",source_reference="ILLUSTRATIVE: schema instrument",created_by=self.user);v.update(kw);return ScopeSchemaVersion.objects.create(**v)
 def authority(self,**kw): return ApprovalAuthority.objects.create(project_id=self.project,created_by=self.user,**kw)
 def revision(self,a,**kw):
  v=dict(authority=a,project_id=self.project,revision_label="1",permitted_action={"code":"approve_work"},issuer_name="ILLUSTRATIVE: Director",external_instrument_identity="ILLUSTRATIVE: AUTH-01",source_reference="ILLUSTRATIVE: AUTH-01",source_location={"page":2,"clause":"4.1"},created_by=self.user);v.update(kw);return ApprovalAuthorityRevision.objects.create(**v)
 def basis(self,r,**kw):
  v=dict(revision=r,basis_type="named_individual",named_individual=self.person,source_reference="ILLUSTRATIVE: holder clause 4.1",created_by=self.user);v.update(kw);return ApprovalAuthorityHolderBasis.objects.create(**v)
 def test_schema_digest_canonical_order(self):
  a=self.schema();b=self.schema(schema_code="ALT",definition={"dimensions":[{"operators":["eq","in"],"value_type":"string","code":"work_package"}]});self.assertEqual(a.canonical_sha256,b.canonical_sha256)
 def test_schema_immutable(self):
  s=self.schema();s.version_label="2"
  with self.assertRaises(ValidationError):s.save()
  with self.assertRaises(ValidationError):s.delete()
 def test_schema_rejects_unsupported_dimension_type(self):
  with self.assertRaises(ValidationError):self.schema(definition={"dimensions":[{"code":"x","value_type":"unsupported","operators":["eq"]}]})
 def test_schema_rejects_duplicate_dimension_codes(self):
  d={"dimensions":[{"code":"x","value_type":"string","operators":["eq"]},{"code":"x","value_type":"string","operators":["eq"]}]}
  with self.assertRaises(ValidationError):self.schema(definition=d)
 def test_schema_versions_share_stable_schema_identity(self):
  sid=uuid.uuid4();a=self.schema(schema_id=sid);b=self.schema(schema_id=sid,version_label="2",definition={"dimensions":[{"code":"area","value_type":"string","operators":["eq"]}]})
  self.assertEqual(a.schema_id,b.schema_id);self.assertNotEqual(a.version_id,b.version_id)
 def test_authority_identity_immutable(self):
  a=self.authority();a.grant_reference="changed"
  with self.assertRaises(ValidationError):a.save()
  with self.assertRaises(ValidationError):a.delete()
 def test_revision_immutable(self):
  r=self.revision(self.authority());r.issuer_name="rewritten"
  with self.assertRaises(ValidationError):r.save()
  with self.assertRaises(ValidationError):r.delete()
 def test_revision_requires_one_source_form(self):
  with self.assertRaises(ValidationError):self.revision(self.authority(),external_instrument_identity="")
 def test_revision_schema_must_be_same_project(self):
  s=self.schema(project_id=uuid.uuid4())
  with self.assertRaises(ValidationError):self.revision(self.authority(),scope_schema_version=s)
 def test_holder_basis_alternatives_are_separate_records(self):
  r=self.revision(self.authority())
  self.basis(r)
  role=RoleOccupancy.objects.create(project_id=self.project,individual=self.person,role_code="PROJECT_DIRECTOR",role_label="Project Director",source_reference="ILLUSTRATIVE: appointment",created_by=self.user)
  self.basis(r,basis_type="role",named_individual=None,role_occupancy=role,role_reference="PROJECT_DIRECTOR")
  self.assertEqual(r.holder_bases.count(),2)
 def test_combined_holder_basis_is_conjunctive(self):
  role=RoleOccupancy.objects.create(project_id=self.project,individual=self.person,role_code="DIRECTOR",role_label="Director",source_reference="ILLUSTRATIVE: appointment",created_by=self.user)
  r=self.revision(self.authority())
  b=self.basis(r,basis_type="individual_and_role",role_occupancy=role,role_reference="DIRECTOR")
  self.assertEqual(b.named_individual_id,role.individual_id)
 def test_combined_basis_rejects_different_individual(self):
  other=IndividualIdentity.objects.create(display_label="ILLUSTRATIVE: B",identity_source_reference="ILLUSTRATIVE: B",created_by=self.user)
  role=RoleOccupancy.objects.create(project_id=self.project,individual=other,role_code="DIRECTOR",role_label="Director",source_reference="ILLUSTRATIVE: appointment",created_by=self.user)
  with self.assertRaises(ValidationError):self.basis(self.revision(self.authority()),basis_type="individual_and_role",role_occupancy=role,role_reference="DIRECTOR")
 def test_holder_basis_is_immutable(self):
  b=self.basis(self.revision(self.authority()));b.source_wording="altered"
  with self.assertRaises(ValidationError):b.save()
  with self.assertRaises(ValidationError):b.delete()
 def test_revision_predecessor_same_grant_and_reason(self):
  a=self.authority();first=self.revision(a)
  with self.assertRaises(ValidationError):self.revision(self.authority(),revision_label="2",predecessor=first,correction_reason="reason")
  with self.assertRaises(ValidationError):self.revision(a,revision_label="2",predecessor=first)
 def test_scope_schema_exact_pin(self):
  s=self.schema();r=self.revision(self.authority(),scope_schema_version=s);self.assertEqual(r.scope_schema_version_id,s.version_id)
 def test_validity_unknown_precision_preserves_raw_source_value(self):
  r=self.revision(self.authority(),validity_precision="unknown",validity_start_source="after mobilisation",source_wording="ILLUSTRATIVE: validity begins after mobilisation")
  self.assertEqual(r.validity_start_source,"after mobilisation")

 def test_postgresql_rejects_direct_mutation_of_registered_foundation_rows(self):
  schema=self.schema()
  authority=self.authority()
  revision=self.revision(authority)
  basis=self.basis(revision)
  mutations=[
   (ScopeSchemaVersion.objects.filter(pk=schema.pk),"version_label","tampered"),
   (ApprovalAuthority.objects.filter(pk=authority.pk),"grant_reference","tampered"),
   (ApprovalAuthorityRevision.objects.filter(pk=revision.pk),"issuer_name","tampered"),
   (ApprovalAuthorityHolderBasis.objects.filter(pk=basis.pk),"source_wording","tampered"),
  ]
  for queryset,field,value in mutations:
   with self.subTest(field=field):
    with self.assertRaises(DatabaseError):
     with transaction.atomic():
      queryset.update(**{field:value})

 def test_role_basis_rejects_free_text_without_historical_occupancy(self):
  r=self.revision(self.authority())
  with self.assertRaises(ValidationError):
   self.basis(r,basis_type="role",named_individual=None,role_reference="PROJECT_DIRECTOR")

 def test_combined_basis_rejects_free_text_without_historical_occupancy(self):
  r=self.revision(self.authority())
  with self.assertRaises(ValidationError):
   self.basis(r,basis_type="individual_and_role",role_reference="PROJECT_DIRECTOR")

 def test_creator_account_only_attribution_preserves_pending_binding_and_event(self):
  from apps.history.identity_services import create_pending_account_binding
  binding,event=create_pending_account_binding(
   project_id=self.project,individual=self.person,account_provider="github",
   account_subject="ILLUSTRATIVE: account-subject",source_reference="ILLUSTRATIVE: binding source",
   established_by=self.user,account_user=self.user,
  )
  authority=ApprovalAuthority.objects.create(
   project_id=self.project,created_by=self.user,creator_account_binding=binding,
   creator_binding_status_event=event,creator_attribution_status="account_only_unverified",
  )
  self.assertEqual(authority.creator_account_binding_id,binding.binding_id)
  self.assertEqual(authority.creator_binding_status_event_id,event.event_id)
  self.assertIsNone(authority.creator_identity_id)

 def test_creator_cannot_claim_verified_identity_from_pending_binding(self):
  from apps.history.identity_services import create_pending_account_binding
  binding,event=create_pending_account_binding(
   project_id=self.project,individual=self.person,account_provider="github",
   account_subject="ILLUSTRATIVE: account-subject-2",source_reference="ILLUSTRATIVE: binding source",
   established_by=self.user,account_user=self.user,
  )
  with self.assertRaises(ValidationError):
   ApprovalAuthority.objects.create(
    project_id=self.project,created_by=self.user,creator_identity=self.person,
    creator_account_binding=binding,creator_binding_status_event=event,
    creator_attribution_status="verified_individual",
   )

 def test_schema_database_trigger_rejects_mismatched_digest_on_direct_insert(self):
  from django.db import connection, DatabaseError, transaction
  import hashlib, json
  from django.utils import timezone
  definition={"dimensions":[{"code":"area","value_type":"string","operators":["eq"]}]}
  wrong_digest="0"*64
  with self.assertRaises(DatabaseError):
   with transaction.atomic():
    with connection.cursor() as cursor:
     cursor.execute(
      """INSERT INTO history_scopeschemaversion
      (version_id,schema_id,project_id,schema_code,version_label,definition,
       comparison_semantics_version,canonical_sha256,source_reference,recorded_at,created_by_id,creator_attribution_status)
      VALUES (%s,%s,%s,%s,%s,%s::jsonb,%s,%s,%s,%s,%s,%s)""",
      [uuid.uuid4(),uuid.uuid4(),self.project,"AUTH_SCOPE","DIRECT-SQL",json.dumps(definition),
       "1","0"*64,"ILLUSTRATIVE: direct SQL",timezone.now(),self.user.pk,"account_only_unverified"],
     )

 def test_schema_database_trigger_accepts_matching_digest_on_direct_insert(self):
  from django.db import connection
  import hashlib, json
  from django.utils import timezone
  definition={"dimensions":[{"code":"area","value_type":"string","operators":["eq"]}]}
  canonical=json.dumps(definition,sort_keys=True,separators=(",",":"),ensure_ascii=False)
  digest=hashlib.sha256(canonical.encode()).hexdigest()
  version_id=uuid.uuid4()
  with connection.cursor() as cursor:
   cursor.execute(
    """INSERT INTO history_scopeschemaversion
    (version_id,schema_id,project_id,schema_code,version_label,definition,
     comparison_semantics_version,canonical_sha256,source_reference,recorded_at,created_by_id,creator_attribution_status)
    VALUES (%s,%s,%s,%s,%s,%s::jsonb,%s,%s,%s,%s,%s,%s)""",
    [version_id,uuid.uuid4(),self.project,"AUTH_SCOPE","DIRECT-SQL-VALID",json.dumps(definition),
     "1",digest,"ILLUSTRATIVE: direct SQL",timezone.now(),self.user.pk,"account_only_unverified"],
   )
  self.assertTrue(ScopeSchemaVersion.objects.filter(pk=version_id).exists())

 def test_postgresql_creator_trigger_rejects_unsubstantiated_verified_identity(self):
  from django.db import connection, DatabaseError, transaction
  from django.utils import timezone
  with self.assertRaises(DatabaseError):
   with transaction.atomic():
    with connection.cursor() as cursor:
     cursor.execute(
      """INSERT INTO history_approvalauthority
      (authority_id,project_id,grant_reference,created_by_id,recorded_at,
       creator_attribution_status,creator_identity_id,creator_account_binding_id,creator_binding_status_event_id)
      VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
      [uuid.uuid4(),self.project,"ILLUSTRATIVE:DIRECT-SQL",self.user.pk,timezone.now(),
       "verified_individual",None,None,None],
     )

 def test_postgresql_holder_trigger_rejects_role_basis_without_role_occupancy(self):
  from django.db import connection, DatabaseError, transaction
  from django.utils import timezone
  revision=self.revision(self.authority())
  with self.assertRaises(DatabaseError):
   with transaction.atomic():
    with connection.cursor() as cursor:
     cursor.execute(
      """INSERT INTO history_approvalauthorityholderbasis
      (basis_id,revision_id,basis_type,named_individual_id,role_occupancy_id,role_reference,
       organisation_id,source_reference,source_wording,basis_fingerprint,created_by_id,recorded_at,
       creator_attribution_status)
      VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
      [uuid.uuid4(),revision.revision_id,"role",None,None,"PROJECT_DIRECTOR",None,
       "ILLUSTRATIVE: role clause","","a"*64,self.user.pk,timezone.now(),"account_only_unverified"],
     )
