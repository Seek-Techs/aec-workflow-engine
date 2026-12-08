import uuid
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from apps.history.grants import ApprovalAuthority, ApprovalAuthorityRevision, ScopeSchemaVersion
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
  v=dict(authority=a,project_id=self.project,revision_label="1",holder_basis_type="named_individual",named_individual=self.person,permitted_action={"code":"approve_work"},issuer_name="ILLUSTRATIVE: Director",external_instrument_identity="ILLUSTRATIVE: AUTH-01",source_reference="ILLUSTRATIVE: AUTH-01",source_location={"page":2,"clause":"4.1"},created_by=self.user);v.update(kw);return ApprovalAuthorityRevision.objects.create(**v)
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
 def test_schema_versions_are_distinct(self):
  a=self.schema();b=self.schema(version_label="2",definition={"dimensions":[{"code":"area","value_type":"string","operators":["eq"]}]});self.assertNotEqual(a.version_id,b.version_id)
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
 def test_named_role_combined_holder_shapes(self):
  role=RoleOccupancy.objects.create(project_id=self.project,individual=self.person,role_code="DIRECTOR",role_label="Director",source_reference="ILLUSTRATIVE: appointment",created_by=self.user)
  self.revision(self.authority(),holder_basis_type="role",named_individual=None,role_occupancy=role)
  self.revision(self.authority(),holder_basis_type="individual_and_role",role_occupancy=role,role_reference="DIRECTOR")
 def test_combined_basis_rejects_different_individual(self):
  other=IndividualIdentity.objects.create(display_label="ILLUSTRATIVE: B",identity_source_reference="ILLUSTRATIVE: B",created_by=self.user)
  role=RoleOccupancy.objects.create(project_id=self.project,individual=other,role_code="DIRECTOR",role_label="Director",source_reference="ILLUSTRATIVE: appointment",created_by=self.user)
  with self.assertRaises(ValidationError):self.revision(self.authority(),holder_basis_type="individual_and_role",role_occupancy=role,role_reference="DIRECTOR")
 def test_revision_predecessor_same_grant_and_reason(self):
  a=self.authority();first=self.revision(a)
  with self.assertRaises(ValidationError):self.revision(self.authority(),revision_label="2",predecessor=first,correction_reason="reason")
  with self.assertRaises(ValidationError):self.revision(a,revision_label="2",predecessor=first)
 def test_scope_schema_exact_pin(self):
  s=self.schema();r=self.revision(self.authority(),scope_schema_version=s);self.assertEqual(r.scope_schema_version_id,s.version_id)
 def test_validity_source_wording_and_unresolved_boundary_preserved(self):
  r=self.revision(self.authority(),validity_precision="date",validity_start_source="1 March",validity_end_source="31 March",validity_end_boundary="unresolved",source_wording="ILLUSTRATIVE: valid through 31 March")
  self.assertEqual(r.validity_end_boundary,"unresolved");self.assertEqual(r.validity_end_source,"31 March")
