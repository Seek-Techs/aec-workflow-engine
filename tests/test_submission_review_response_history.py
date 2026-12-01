import hashlib
import uuid
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from apps.evidence.models import EvidenceAsset
from apps.history.models import (
    ContractorResponse,
    ContractorSubmission,
    ReviewComment,
    ReviewCommentRevision,
    ReviewCommentStatusEvent,
    SubmissionVersion,
    SubmissionVersionEvent,
)


class SubmissionReviewResponseHistoryTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="contractor-review-user")
        self.project_id = uuid.uuid4()
        self.other_project_id = uuid.uuid4()
        self.now = timezone.now()
        self.submission = ContractorSubmission.objects.create(
            project_id=self.project_id,
            submission_reference="MS-DRAIN-001",
            title="Drainage Method Statement",
            work_package_reference="E8 South Drainage",
            contractor_name_snapshot="Illustrative Drainage Contractor",
            created_by=self.user,
        )
        self.version_1 = self.make_version("Rev 01", "Initial method statement")
        self.comment = ReviewComment.objects.create(
            project_id=self.project_id,
            submission_version=self.version_1,
            comment_reference="REV-COM-001",
            created_by=self.user,
        )
        self.comment_revision = self.make_comment_revision()

    def attribution(self, **overrides):
        values = {
            "project_id": self.project_id,
            "actor": self.user,
            "actor_kind": "individual",
            "actor_display_name": "Contractor Representative / Reviewer",
            "occurred_at": self.now,
            "time_quality": "exact",
            "source_reference": "Illustrative review register REV-COM-001",
        }
        values.update(overrides)
        return values

    def make_version(self, label, text, **overrides):
        values = {
            "submission": self.submission,
            "revision_label": label,
            "content": {"description": text},
            "contractor_name_snapshot": "Illustrative Drainage Contractor",
            **self.attribution(),
        }
        values.update(overrides)
        obj = SubmissionVersion(**values)
        obj.save()
        return obj

    def make_comment_revision(self, **overrides):
        values = {
            "comment": self.comment,
            "revision_label": "Rev 01",
            "comment_text": "Clarify the proposed dewatering and discharge arrangements.",
            "subject_reference": "Section 5.2, Method Statement Rev 01",
            "severity": "major",
            **self.attribution(),
        }
        values.update(overrides)
        obj = ReviewCommentRevision(**values)
        obj.save()
        return obj

    def make_response(self, text, **overrides):
        values = {
            "comment": self.comment,
            "response_text": text,
            "contractor_name_snapshot": "Illustrative Drainage Contractor",
            **self.attribution(),
        }
        values.update(overrides)
        obj = ContractorResponse(**values)
        obj.save()
        return obj

    def test_submission_identity_is_stable_and_versions_are_immutable(self):
        self.assertEqual(self.version_1.submission_id, self.submission.submission_id)
        with self.assertRaises(ValidationError):
            self.submission.save()
        self.version_1.content = {"description": "Silently overwritten"}
        with self.assertRaises(ValidationError):
            self.version_1.save()
        with self.assertRaises(ValidationError):
            self.version_1.delete()

    def test_resubmission_creates_distinct_version_and_preserves_predecessor(self):
        version_2 = self.make_version(
            "Rev 02",
            "Revised method statement",
            supersedes_revision_id=self.version_1.revision_id,
            correction_reason="Formal resubmission addressing review comments.",
            occurred_at=self.now + timedelta(days=2),
        )
        self.assertNotEqual(version_1_id := self.version_1.revision_id, version_2.revision_id)
        self.assertEqual(version_2.supersedes_revision_id, version_1_id)
        self.assertEqual(self.version_1.content["description"], "Initial method statement")

    def test_submission_version_rejects_cross_project_or_cross_submission_predecessor(self):
        with self.assertRaises(ValidationError):
            self.make_version("Bad project", "Wrong project", project_id=self.other_project_id)

        other = ContractorSubmission.objects.create(
            project_id=self.project_id,
            submission_reference="MS-OTHER-002",
            title="Different submission",
            created_by=self.user,
        )
        invalid = SubmissionVersion(
            submission=other,
            revision_label="Rev 02",
            content={"description": "Invalid predecessor"},
            supersedes_revision_id=self.version_1.revision_id,
            correction_reason="Must not cross submission identity.",
            **self.attribution(),
        )
        with self.assertRaises(ValidationError):
            invalid.save()

    def test_review_comment_pins_exact_submission_version(self):
        self.assertEqual(self.comment.submission_version_id, self.version_1.revision_id)
        version_2 = self.make_version(
            "Rev 02", "Resubmitted version",
            supersedes_revision_id=self.version_1.revision_id,
            correction_reason="Resubmission",
        )
        self.assertNotEqual(self.comment.submission_version_id, version_2.revision_id)
        with self.assertRaises(ValidationError):
            self.comment.save()

    def test_review_comment_revision_is_immutable_and_correction_linked(self):
        revised = self.make_comment_revision(
            revision_label="Rev 02",
            comment_text="Clarify dewatering, discharge point and environmental controls.",
            supersedes_revision_id=self.comment_revision.revision_id,
            correction_reason="Reviewer clarification.",
        )
        self.assertEqual(revised.supersedes_revision_id, self.comment_revision.revision_id)
        self.comment_revision.comment_text = "Overwritten"
        with self.assertRaises(ValidationError):
            self.comment_revision.save()
        with self.assertRaises(ValidationError):
            self.comment_revision.delete()

    def test_review_comment_revision_rejects_cross_project_and_cross_comment_predecessor(self):
        with self.assertRaises(ValidationError):
            self.make_comment_revision(
                revision_label="Wrong project",
                project_id=self.other_project_id,
            )
        other_comment = ReviewComment.objects.create(
            project_id=self.project_id,
            submission_version=self.version_1,
            comment_reference="REV-COM-OTHER",
            created_by=self.user,
        )
        invalid = ReviewCommentRevision(
            comment=other_comment,
            revision_label="Rev 02",
            comment_text="Invalid predecessor link",
            subject_reference="Section 2",
            supersedes_revision_id=self.comment_revision.revision_id,
            correction_reason="Predecessor belongs to another comment.",
            **self.attribution(),
        )
        with self.assertRaises(ValidationError):
            invalid.save()

    def test_review_comment_status_events_are_append_only_and_do_not_auto_close_on_response(self):
        opened = ReviewCommentStatusEvent(
            comment=self.comment,
            comment_revision=self.comment_revision,
            from_status="",
            to_status=ReviewCommentStatusEvent.STATUS_OPEN,
            **self.attribution(),
        )
        opened.save()
        response = self.make_response("We will provide a revised dewatering arrangement.")
        self.assertEqual(self.comment.status_events.count(), 1)
        self.assertEqual(response.comment_id, self.comment.comment_id)
        self.assertEqual(opened.to_status, ReviewCommentStatusEvent.STATUS_OPEN)
        closed = ReviewCommentStatusEvent(
            comment=self.comment,
            comment_revision=self.comment_revision,
            from_status=ReviewCommentStatusEvent.STATUS_OPEN,
            to_status=ReviewCommentStatusEvent.STATUS_CLOSED,
            reason="Reviewer verified the response and revised submission.",
            **self.attribution(occurred_at=self.now + timedelta(days=3)),
        )
        closed.save()
        self.assertLess(opened.recorded_at, closed.recorded_at)
        with self.assertRaises(ValidationError):
            closed.save()

    def test_review_comment_status_event_rejects_cross_project_and_mismatched_revision(self):
        wrong_project = ReviewCommentStatusEvent(
            comment=self.comment,
            from_status="",
            to_status=ReviewCommentStatusEvent.STATUS_OPEN,
            **self.attribution(project_id=self.other_project_id),
        )
        with self.assertRaises(ValidationError):
            wrong_project.save()
        other_comment = ReviewComment.objects.create(
            project_id=self.project_id,
            submission_version=self.version_1,
            comment_reference="REV-COM-OTHER-2",
            created_by=self.user,
        )
        other_revision = ReviewCommentRevision(
            comment=other_comment,
            revision_label="Rev 01",
            comment_text="Other comment",
            subject_reference="Section 4",
            **self.attribution(),
        )
        other_revision.save()
        mismatched = ReviewCommentStatusEvent(
            comment=self.comment,
            comment_revision=other_revision,
            from_status="",
            to_status=ReviewCommentStatusEvent.STATUS_OPEN,
            **self.attribution(),
        )
        with self.assertRaises(ValidationError):
            mismatched.save()

    def test_multiple_contractor_responses_are_distinct_and_history_is_preserved(self):
        first = self.make_response("Response 1: revised dewatering proposal will follow.")
        second = self.make_response(
            "Response 2: revised dewatering proposal attached.",
            occurred_at=self.now + timedelta(days=6),
        )
        responses = list(self.comment.contractor_responses.order_by("occurred_at", "recorded_at", "event_id"))
        self.assertEqual([item.event_id for item in responses], [first.event_id, second.event_id])
        self.assertEqual(len(responses), 2)
        self.assertEqual(first.response_text, "Response 1: revised dewatering proposal will follow.")

    def test_response_can_pin_resubmission_version_and_rejects_cross_submission_version(self):
        version_2 = self.make_version(
            "Rev 02", "Resubmitted method statement",
            supersedes_revision_id=self.version_1.revision_id,
            correction_reason="Formal response resubmission.",
        )
        response = self.make_response("See revised Section 5.2.", submission_version=version_2)
        self.assertEqual(response.submission_version_id, version_2.revision_id)

        other = ContractorSubmission.objects.create(
            project_id=self.project_id,
            submission_reference="MS-OTHER-003",
            title="Different submission",
            created_by=self.user,
        )
        other_version = SubmissionVersion(
            submission=other,
            revision_label="Rev 01",
            content={"description": "Unrelated"},
            **self.attribution(),
        )
        other_version.save()
        invalid = ContractorResponse(
            comment=self.comment,
            submission_version=other_version,
            response_text="Must not cross submission context.",
            **self.attribution(),
        )
        with self.assertRaises(ValidationError):
            invalid.save()

    def test_response_correction_preserves_original_and_requires_reason(self):
        first = self.make_response("Original contractor response.")
        with self.assertRaises(ValidationError):
            self.make_response("Corrected response without reason.", supersedes_response=first)
        corrected = self.make_response(
            "Corrected response with clarified method reference.",
            supersedes_response=first,
            correction_reason="Correction to cited method statement section.",
        )
        self.assertEqual(corrected.supersedes_response_id, first.event_id)
        self.assertEqual(first.response_text, "Original contractor response.")

    def test_response_rejects_cross_project_or_other_comment_supersession(self):
        with self.assertRaises(ValidationError):
            self.make_response("Wrong project", project_id=self.other_project_id)
        other_comment = ReviewComment.objects.create(
            project_id=self.project_id,
            submission_version=self.version_1,
            comment_reference="REV-COM-OTHER-3",
            created_by=self.user,
        )
        prior = self.make_response("Response to original comment.")
        invalid = ContractorResponse(
            comment=other_comment,
            response_text="Invalid cross-comment supersession.",
            supersedes_response=prior,
            correction_reason="Invalid relationship.",
            **self.attribution(),
        )
        with self.assertRaises(ValidationError):
            invalid.save()

    def test_unknown_occurrence_time_must_be_explicit_and_record_time_is_preserved(self):
        response = self.make_response(
            "Imported historical response with unknown occurrence time.",
            occurred_at=None,
            time_quality="unknown",
            actor_kind="imported",
            actor=None,
            actor_display_name="Imported contractor response register",
        )
        self.assertIsNone(response.occurred_at)
        self.assertEqual(response.time_quality, "unknown")
        self.assertIsNotNone(response.recorded_at)


    def test_contractor_submission_time_project_receipt_and_system_record_time_are_distinct(self):
        contractor_submitted_at = self.now - timedelta(hours=5)
        version = self.make_version(
            "Imported Rev 02",
            "Contractor submitted this version before it was entered into the project system.",
            occurred_at=contractor_submitted_at,
        )
        received_at = self.now - timedelta(hours=2)
        receipt = SubmissionVersionEvent(
            submission_version=version,
            event_type=SubmissionVersionEvent.EVENT_RECEIVED,
            **self.attribution(occurred_at=received_at),
        )
        receipt.save()
        self.assertEqual(version.occurred_at, contractor_submitted_at)
        self.assertEqual(receipt.occurred_at, received_at)
        self.assertGreater(receipt.recorded_at, receipt.occurred_at)
        self.assertNotEqual(version.occurred_at, receipt.occurred_at)
        receipt.reason = "Attempted mutation"
        with self.assertRaises(ValidationError):
            receipt.save()

    def test_submission_version_event_rejects_cross_project_and_requires_reason_for_return(self):
        wrong_project = SubmissionVersionEvent(
            submission_version=self.version_1,
            event_type=SubmissionVersionEvent.EVENT_RECEIVED,
            **self.attribution(project_id=self.other_project_id),
        )
        with self.assertRaises(ValidationError):
            wrong_project.save()
        returned = SubmissionVersionEvent(
            submission_version=self.version_1,
            event_type=SubmissionVersionEvent.EVENT_RETURNED,
            **self.attribution(),
        )
        with self.assertRaises(ValidationError):
            returned.save()


    def test_submission_file_reference_must_resolve_to_same_project_evidence_asset(self):
        with self.assertRaises(ValidationError):
            self.make_version(
                "Missing file asset",
                "",
                content={},
                file_asset_id=uuid.uuid4(),
            )

        payload = b"illustrative submission file"
        asset = EvidenceAsset.objects.create(
            project_id=self.other_project_id,
            file=SimpleUploadedFile("submission.pdf", payload, content_type="application/pdf"),
            file_name="submission.pdf",
            media_type="application/pdf",
            file_size=len(payload),
            content_hash=hashlib.sha256(payload).hexdigest(),
            uploaded_by=self.user,
        )
        with self.assertRaises(ValidationError):
            self.make_version(
                "Cross-project file asset",
                "",
                content={},
                file_asset_id=asset.evidence_asset_id,
            )
