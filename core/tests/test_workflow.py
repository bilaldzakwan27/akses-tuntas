"""State-transition invariants, concurrency control, and safe public data."""

import json

from django.core.exceptions import ValidationError

from core.models import ActionRecord, AuditEvent, Case
from core.services import assign_case, create_case, lookup_case, public_snapshot, record_action, start_case

from .helpers import AksesTuntasTestCase


class WorkflowInvariantTests(AksesTuntasTestCase):
    def test_complete_supported_workflow_stops_at_awaiting_check_with_an_audit_trail(self):
        case, code = self.make_case(description="  Jalur landai terhalang kursi pada lokasi uji.  ")
        self.assertEqual(case.status, "received")
        self.assertEqual(case.description, "Jalur landai terhalang kursi pada lokasi uji.")
        initial_version = case.version

        case = self.assigned_case(case)
        self.assertEqual(case.status, "assigned")
        self.assertEqual(case.assignee, self.worker)
        self.assertEqual(case.checker, self.checker)
        case = start_case(actor=self.worker, case_id=case.pk, expected_version=case.version)
        self.assertEqual(case.status, "in_progress")
        case = record_action(
            actor=self.worker, case_id=case.pk,
            summary="Kursi telah dipindahkan dari jalur masuk.",
            remaining_blocker="Menunggu pemeriksaan kondisi jalur.", expected_version=case.version,
        )

        case.refresh_from_db()
        self.assertEqual(case.status, "awaiting_check")
        self.assertGreater(case.version, initial_version)
        self.assertEqual(lookup_case(code).status, "awaiting_check")
        action = ActionRecord.objects.get(case=case)
        self.assertEqual(action.actor, self.worker)
        self.assertEqual(action.remaining_blocker, case.blocker_note)
        events = AuditEvent.objects.filter(case=case)
        self.assertGreaterEqual(events.count(), 4)
        self.assertTrue(events.filter(actor=self.manager).exists())
        self.assertTrue(events.filter(actor=self.worker).exists())

    def test_action_cannot_bypass_start(self):
        case = self.assigned_case()
        self.assert_rejected_without_mutation(case, ValidationError, lambda: record_action(
            actor=self.worker, case_id=case.pk, summary="Kursi sudah dipindahkan dari jalur.", expected_version=case.version,
        ))

    def test_assignment_cannot_replace_a_case_already_being_handled(self):
        case = self.in_progress_case()
        self.assert_rejected_without_mutation(case, ValidationError, lambda: assign_case(
            **self.assignment_data(case, assignee=self.second_worker, action_plan="Rencana baru tidak boleh menimpa pekerjaan berjalan.")
        ))

    def test_awaiting_check_cannot_restart_repeat_action_or_close_via_existing_services(self):
        case = self.awaiting_case()
        operations = [
            lambda: start_case(actor=self.worker, case_id=case.pk, expected_version=case.version),
            lambda: record_action(actor=self.worker, case_id=case.pk, summary="Tindakan kedua tidak boleh mengubah hasil.", expected_version=case.version),
            lambda: assign_case(**self.assignment_data(case)),
        ]
        for operation in operations:
            with self.subTest(operation=operation):
                self.assert_rejected_without_mutation(case, ValidationError, operation)
        case.refresh_from_db()
        self.assertEqual(case.status, "awaiting_check")
        self.assertEqual(ActionRecord.objects.filter(case=case).count(), 1)

    def test_stale_versions_are_rejected_atomically_at_every_write_transition(self):
        for transition in ("assign", "start", "action"):
            with self.subTest(transition=transition):
                case = self.assigned_case()
                if transition == "assign":
                    operation = lambda: assign_case(**self.assignment_data(case, expected_version=case.version - 1, action_plan="Rencana dari halaman lama harus ditolak."))
                elif transition == "start":
                    operation = lambda: start_case(actor=self.worker, case_id=case.pk, expected_version=case.version - 1)
                else:
                    case = start_case(actor=self.worker, case_id=case.pk, expected_version=case.version)
                    operation = lambda: record_action(actor=self.worker, case_id=case.pk, summary="Tindakan dari halaman lama harus ditolak.", expected_version=case.version - 1)
                self.assert_rejected_without_mutation(case, ValidationError, operation)

    def test_invalid_descriptions_do_not_create_partial_cases_or_audit_events(self):
        for description in ("", " " * 20, "pendek", "x" * 3001):
            with self.subTest(length=len(description)):
                before = (Case.objects.count(), AuditEvent.objects.count())
                with self.assertRaises(ValidationError):
                    create_case(self.location, description)
                self.assertEqual((Case.objects.count(), AuditEvent.objects.count()), before)

    def test_invalid_plans_actions_and_barrier_type_leave_records_unchanged(self):
        case, _ = self.make_case()
        for value in ("", " " * 20, "pendek", "x" * 2001):
            with self.subTest(field="action_plan", length=len(value)):
                self.assert_rejected_without_mutation(case, ValidationError, lambda: assign_case(**self.assignment_data(case, action_plan=value)))
        self.assert_rejected_without_mutation(case, ValidationError, lambda: assign_case(**self.assignment_data(case, barrier_type="untrusted-value")))

        case = self.in_progress_case(case)
        for value in ("", " " * 20, "pendek", "x" * 2001):
            with self.subTest(field="summary", length=len(value)):
                self.assert_rejected_without_mutation(case, ValidationError, lambda: record_action(
                    actor=self.worker, case_id=case.pk, summary=value, expected_version=case.version,
                ))

    def test_public_snapshot_and_lookup_exclude_private_staff_data_and_secrets(self):
        case, code = self.make_case()
        secret_note = "PRIVATE_INTERNAL_NOTE_7ea5271b"
        case = self.assigned_case(case, internal_note=secret_note)
        snapshot = public_snapshot(case)
        serialized = json.dumps(snapshot, default=str)
        for private_value in (secret_note, code, case.token_hash):
            self.assertNotIn(private_value, serialized)
        for private_key in ("internal_note", "token_hash", "tracking_code", "assignee", "checker"):
            self.assertNotIn(private_key, snapshot)
        self.assertEqual(snapshot["reference"], case.reference)
        self.assertEqual(lookup_case(code).pk, case.pk)
        for unknown in ("", "not-a-code", case.reference, "AT-00000000-00000000-00000000-00000000"):
            with self.subTest(unknown=unknown):
                self.assertIsNone(lookup_case(unknown))

