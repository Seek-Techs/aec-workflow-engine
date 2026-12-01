import uuid
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.history.models import (
    DocumentVersion, DocumentVersionEvent, Requirement, RequirementDetermination,
    RequirementRevision, SourceDocument,
)


class HistoricalPrimitiveModelTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="history-reviewer")
        self.project_id = uuid.uuid4()
        self.now = timezone.now()
        self.document = SourceDocument.objects.create(
            project_id=self.project_id,
            document_number="DRG-004",
            title="Drainage layout",
            created_by=self.user,
        )

    def revision_fields(self):
        return {
            "project_id": self.project_id,
            "revision_label": "Rev 02",
            "content": {"title": "Drainage layout", "status": "issued"},
            "actor": self.user,
            "actor_kind": "individual",
            "actor_display_name": "History Reviewer",
            "occurred_at": self.now,
            "time_quality": "exact",
            "source_reference": "Illustrative source register row 4",
        }

    def test_document_identity_is_stable_and_version_is_immutable(self):
        version = DocumentVersion(
            source_document=self.document,
            **self.revision_fields(),
        )
        version.save()
        version.content = {"title": "silently changed"}
        with self.assertRaises(ValidationError):
            version.save()
        with self.assertRaises(ValidationError):
            version.delete()

        self.document.title = "Changed identity"
        with self.assertRaises(ValidationError):
            self.document.save()

    def test_document_version_must_share_project_with_document_identity(self):
        version = DocumentVersion(
            source_document=self.document,
            **{**self.revision_fields(), "project_id": uuid.uuid4()},
        )
        with self.assertRaises(ValidationError):
            version.save()

    def test_revision_rejects_dangling_predecessor_reference(self):
        version = DocumentVersion(
            source_document=self.document,
            **{
                **self.revision_fields(),
                "supersedes_revision_id": uuid.uuid4(),
                "correction_reason": "Correcting a prior revision.",
            },
        )
        with self.assertRaises(ValidationError):
            version.save()

    def test_revision_rejects_predecessor_from_another_project(self):
        other_project_id = uuid.uuid4()
        other_document = SourceDocument.objects.create(
            project_id=other_project_id,
            document_number="DRG-OTHER",
            title="Other project drainage layout",
            created_by=self.user,
        )
        predecessor = DocumentVersion(
            source_document=other_document,
            **{
                **self.revision_fields(),
                "project_id": other_project_id,
                "revision_label": "Rev 01",
            },
        )
        predecessor.save()

        candidate = DocumentVersion(
            source_document=self.document,
            **{
                **self.revision_fields(),
                "supersedes_revision_id": predecessor.revision_id,
                "correction_reason": "Attempted cross-project predecessor.",
            },
        )
        with self.assertRaises(ValidationError):
            candidate.save()

    def test_document_issue_and_project_receipt_are_distinct_immutable_events(self):
        version = DocumentVersion(source_document=self.document, **self.revision_fields())
        version.save()
        # Issue time has one authoritative representation: the issued lifecycle event.
        self.assertFalse(hasattr(version, "issued_at"))
        issued = DocumentVersionEvent(
            document_version=version,
            project_id=self.project_id,
            event_type=DocumentVersionEvent.EVENT_ISSUED,
            actor=self.user,
            actor_kind="individual",
            actor_display_name="Document originator",
            occurred_at=self.now,
            time_quality="exact",
        )
        issued.save()
        received = DocumentVersionEvent(
            document_version=version,
            project_id=self.project_id,
            event_type=DocumentVersionEvent.EVENT_RECEIVED,
            actor=self.user,
            actor_kind="individual",
            actor_display_name="Document controller",
            occurred_at=self.now + timedelta(days=2),
            time_quality="exact",
        )
        received.save()
        self.assertNotEqual(issued.event_id, received.event_id)
        self.assertLess(issued.recorded_at, received.recorded_at)
        received.reason = "Attempt to rewrite receipt history"
        with self.assertRaises(ValidationError):
            received.save()

    def test_unknown_occurrence_time_is_explicit_and_not_substituted(self):
        version = DocumentVersion(
            source_document=self.document,
            **{
                **self.revision_fields(),
                "occurred_at": None,
                "time_quality": "unknown",
            },
        )
        version.save()
        self.assertIsNone(version.occurred_at)
        self.assertIsNotNone(version.recorded_at)

    def test_requirement_revision_requires_source_or_manual_basis(self):
        requirement = Requirement.objects.create(
            project_id=self.project_id,
            requirement_code="REQ-DRAIN-004",
            created_by=self.user,
        )
        invalid = RequirementRevision(
            requirement=requirement,
            wording="Invert level shall comply.",
            **{k: v for k, v in self.revision_fields().items() if k != "content"},
        )
        with self.assertRaises(ValidationError):
            invalid.save()

        valid = RequirementRevision(
            requirement=requirement,
            wording="Invert level shall comply with the approved drawing.",
            manual_basis="Requirement transcribed from signed site instruction SI-004.",
            **{k: v for k, v in self.revision_fields().items() if k != "content"},
        )
        valid.save()
        self.assertEqual(valid.requirement_id, requirement.requirement_id)

    def test_requirement_confirmation_and_applicability_are_separate_determinations(self):
        requirement = Requirement.objects.create(
            project_id=self.project_id,
            requirement_code="REQ-DRAIN-005",
            created_by=self.user,
        )
        revision = RequirementRevision(
            requirement=requirement,
            wording="Channel invert shall match the approved profile.",
            manual_basis="Illustrative requirement basis.",
            **{k: v for k, v in self.revision_fields().items() if k != "content"},
        )
        revision.save()
        confirmation = RequirementDetermination(
            requirement_revision=revision,
            project_id=self.project_id,
            determination_type="confirmation",
            outcome="confirmed",
            actor=self.user,
            actor_kind="individual",
            actor_display_name="Consultant Engineer",
            occurred_at=self.now,
            time_quality="exact",
        )
        confirmation.save()
        applicability = RequirementDetermination(
            requirement_revision=revision,
            project_id=self.project_id,
            determination_type="applicability",
            outcome="not_applicable",
            reason="The requirement does not apply to the identified work package.",
            scope={"work_package": "WP-02"},
            actor=self.user,
            actor_kind="individual",
            actor_display_name="Consultant Engineer",
            occurred_at=self.now,
            time_quality="exact",
        )
        applicability.save()
        self.assertNotEqual(confirmation.event_id, applicability.event_id)

        invalid = RequirementDetermination(
            requirement_revision=revision,
            project_id=self.project_id,
            determination_type="confirmation",
            outcome="not_applicable",
            actor=self.user,
            actor_kind="individual",
            actor_display_name="Consultant Engineer",
            occurred_at=self.now,
            time_quality="exact",
        )
        with self.assertRaises(ValidationError):
            invalid.save()
