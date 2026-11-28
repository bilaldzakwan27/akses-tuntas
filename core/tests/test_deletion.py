"""Reversible removal must preserve history, permissions, and public privacy."""

import json

from django.core.exceptions import PermissionDenied, ValidationError
from django.test import Client
from django.urls import reverse

from core.models import ActionRecord, AuditEvent, Case
from core.services import (
    assign_case, delete_case, lookup_case, public_snapshot, record_action,
    restore_case, start_case, trashed_cases, visible_cases,
)

from .helpers import AksesTuntasTestCase


class ReversibleDeletionTests(AksesTuntasTestCase):
    deletion_reason = "Laporan uji dipindahkan sementara ke Sampah."
    preserved_fields = (
        "id", "facility_id", "location_id", "description", "status", "barrier_type",
        "assignee_id", "checker_id", "action_plan", "blocker_note", "internal_note",
        "token_hash", "created_at",
    )

    def remove_case(self, case, *, actor=None, reason=None):
        return delete_case(
            actor=actor or self.manager, case_id=case.pk,
            reason=self.deletion_reason if reason is None else reason,
            expected_version=case.version,
        )

    def preserved_record(self, case):
        return Case.objects.filter(pk=case.pk).values(*self.preserved_fields).get()

    def test_delete_restore_preserves_report_history_assignment_and_tracking_identity(self):
        case, code = self.make_case()
        case = self.awaiting_case(case, internal_note="Catatan internal yang harus tetap ada.")
        original = self.preserved_record(case)
        original_actions = list(ActionRecord.objects.filter(case=case).order_by("pk").values())
        original_events = list(AuditEvent.objects.filter(case=case).order_by("pk").values())
        original_version = case.version

        case = self.remove_case(case, reason=f"  {self.deletion_reason}  ")
        self.assertIsNotNone(case.deleted_at)
        self.assertEqual(case.deleted_by_id, self.manager.pk)
        self.assertEqual(case.deletion_reason, self.deletion_reason)
        self.assertEqual(case.version, original_version + 1)
        self.assertEqual(self.preserved_record(case), original)
        deleted_event = AuditEvent.objects.get(case=case, kind="deleted")
        self.assertEqual(deleted_event.actor_id, self.manager.pk)
        self.assertEqual(deleted_event.internal_note, self.deletion_reason)
        self.assertEqual(deleted_event.public_note, "")

        case = restore_case(actor=self.manager, case_id=case.pk, expected_version=case.version)
        self.assertIsNone(case.deleted_at)
        self.assertIsNone(case.deleted_by_id)
        self.assertEqual(case.deletion_reason, "")
        self.assertEqual(case.version, original_version + 2)
        self.assertEqual(self.preserved_record(case), original)
        self.assertEqual(list(ActionRecord.objects.filter(case=case).order_by("pk").values()), original_actions)
        self.assertEqual(
            list(AuditEvent.objects.filter(pk__in=[event["id"] for event in original_events]).order_by("pk").values()),
            original_events,
        )
        restored_event = AuditEvent.objects.get(case=case, kind="restored")
        self.assertEqual(restored_event.actor_id, self.manager.pk)
        self.assertEqual(restored_event.public_note, "")
        self.assertEqual(lookup_case(code).pk, case.pk)
        self.assertEqual(Case.objects.count(), 1)

    def test_only_active_same_facility_managers_can_delete_restore_or_read_trash(self):
        active = self.assigned_case()
        deleted = self.remove_case(self.assigned_case())
        inactive = self.make_staff("inactive_deletion_manager", self.facility, "manager")
        inactive.is_active = False
        inactive.save(update_fields=["is_active"])
        for actor in (None, self.worker, self.checker, self.other_manager, self.no_profile_user, inactive):
            with self.subTest(actor=getattr(actor, "username", "anonymous")):
                self.assert_rejected_without_mutation(active, PermissionDenied, lambda: delete_case(
                    actor=actor, case_id=active.pk, reason=self.deletion_reason, expected_version=active.version,
                ))
                self.assert_rejected_without_mutation(deleted, PermissionDenied, lambda: restore_case(
                    actor=actor, case_id=deleted.pk, expected_version=deleted.version,
                ))
                if actor != self.other_manager:
                    with self.assertRaises(PermissionDenied):
                        list(trashed_cases(actor))
        self.assertEqual(list(trashed_cases(self.other_manager)), [])

    def test_stale_delete_and_restore_versions_leave_case_and_history_unchanged(self):
        case = self.assigned_case()
        self.assert_rejected_without_mutation(case, ValidationError, lambda: delete_case(
            actor=self.manager, case_id=case.pk, reason=self.deletion_reason, expected_version=case.version - 1,
        ))
        case = self.remove_case(case)
        self.assert_rejected_without_mutation(case, ValidationError, lambda: restore_case(
            actor=self.manager, case_id=case.pk, expected_version=case.version - 1,
        ))

    def test_deleted_cases_reject_all_workflow_writes_and_keep_authorization_checks(self):
        for transition in ("assign", "start", "action"):
            with self.subTest(transition=transition):
                if transition == "assign":
                    case, _ = self.make_case()
                    authorized_actor, wrong_role, foreign_actor = self.manager, self.worker, self.other_manager
                elif transition == "start":
                    case = self.assigned_case()
                    authorized_actor, wrong_role, foreign_actor = self.worker, self.manager, self.other_worker
                else:
                    case = self.in_progress_case()
                    authorized_actor, wrong_role, foreign_actor = self.worker, self.checker, self.other_worker
                case = self.remove_case(case)

                def attempt(actor):
                    if transition == "assign":
                        return assign_case(**self.assignment_data(case, actor=actor))
                    if transition == "start":
                        return start_case(actor=actor, case_id=case.pk, expected_version=case.version)
                    return record_action(
                        actor=actor, case_id=case.pk, summary="Tindakan tidak boleh masuk saat laporan berada di Sampah.",
                        expected_version=case.version,
                    )

                self.assert_rejected_without_mutation(case, ValidationError, lambda: attempt(authorized_actor))
                for actor in (wrong_role, foreign_actor):
                    self.assert_rejected_without_mutation(case, PermissionDenied, lambda: attempt(actor))

    def test_invalid_reasons_and_repeated_delete_restore_cannot_create_partial_changes(self):
        case, _ = self.make_case()
        for reason in ("", " " * 20, "ab", "x" * 501):
            with self.subTest(reason_length=len(reason)):
                self.assert_rejected_without_mutation(case, ValidationError, lambda: delete_case(
                    actor=self.manager, case_id=case.pk, reason=reason, expected_version=case.version,
                ))
        self.assert_rejected_without_mutation(case, ValidationError, lambda: restore_case(
            actor=self.manager, case_id=case.pk, expected_version=case.version,
        ))
        case = self.remove_case(case)
        self.assert_rejected_without_mutation(case, ValidationError, lambda: self.remove_case(case))
        case = restore_case(actor=self.manager, case_id=case.pk, expected_version=case.version)
        self.assert_rejected_without_mutation(case, ValidationError, lambda: restore_case(
            actor=self.manager, case_id=case.pk, expected_version=case.version,
        ))

    def test_deletion_revokes_public_lookup_and_existing_session_until_retracked_after_restore(self):
        case, code = self.make_case()
        visitor = Client()
        self.assertRedirects(visitor.post(reverse("core:track"), {"code": code}), reverse("core:status"), fetch_redirect_response=False)
        self.assertEqual(visitor.get(reverse("core:status")).status_code, 200)

        case = self.remove_case(case)
        self.assertIsNone(lookup_case(code))
        response = visitor.get(reverse("core:status"))
        self.assertRedirects(response, reverse("core:track"), fetch_redirect_response=False)
        self.assertNotIn("tracked_case_id", visitor.session)
        self.assertNotIn("tracked_token_hash", visitor.session)
        outsider = Client()
        response = outsider.post(reverse("core:track"), {"code": code})
        self.assertEqual(response.status_code, 400)
        self.assertNotContains(response, case.description, status_code=400)
        self.assertNotIn("tracked_case_id", outsider.session)

        case = restore_case(actor=self.manager, case_id=case.pk, expected_version=case.version)
        self.assertEqual(lookup_case(code).pk, case.pk)
        self.assertRedirects(visitor.get(reverse("core:status")), reverse("core:track"), fetch_redirect_response=False)
        self.assertRedirects(visitor.post(reverse("core:track"), {"code": code}), reverse("core:status"), fetch_redirect_response=False)
        self.assertContains(visitor.get(reverse("core:status")), case.reference)

    def test_restored_public_timeline_excludes_private_audit_events_and_internal_notes(self):
        case, code = self.make_case()
        private_case_note = "PRIVATE_CASE_NOTE_9dbfb375"
        private_audit_note = "PRIVATE_AUDIT_NOTE_8ff41dc4"
        private_reason = "PRIVATE_DELETION_REASON_ee2c2193"
        private_event_label = "PRIVATE_ADMIN_EVENT_e9622cdc"
        private_event_body = "PRIVATE_ADMIN_EVENT_BODY_8a8cc490"
        case = self.awaiting_case(case, internal_note=private_case_note)
        visitor = Client()
        visitor.post(reverse("core:track"), {"code": code})
        public_events_before = list(visitor.get(reverse("core:status")).context["events"])
        AuditEvent.objects.filter(case=case, kind="received").update(internal_note=private_audit_note)
        AuditEvent.objects.create(
            case=case, actor=self.manager, kind="internal_review", label=private_event_label,
            public_note=private_event_body, internal_note=private_audit_note,
        )
        case = self.remove_case(case, reason=private_reason)
        self.assertNotIn(private_reason, json.dumps(public_snapshot(case), default=str))
        case = restore_case(actor=self.manager, case_id=case.pk, expected_version=case.version)

        response = visitor.get(reverse("core:status"))
        self.assertEqual(response.status_code, 200)
        public_events_after = list(response.context["events"])
        self.assertEqual(public_events_after, public_events_before)
        for secret in (private_case_note, private_audit_note, private_reason, private_event_label, private_event_body):
            self.assertNotContains(response, secret)
            self.assertNotIn(secret, str(public_events_after))
        for event in public_events_after:
            self.assertNotIn("internal_note", event)
        for key in ("deleted_at", "deleted_by", "deletion_reason", "internal_note"):
            self.assertNotIn(key, response.context["public_case"])

    def test_active_dashboards_and_trash_keep_role_and_facility_scopes_separate(self):
        active = self.assigned_case()
        own_deleted = self.remove_case(self.assigned_case())
        foreign, _ = self.make_case(location=self.other_location)
        foreign_deleted = self.remove_case(foreign, actor=self.other_manager)

        for actor in (self.manager, self.worker, self.checker):
            with self.subTest(actor=actor.username):
                self.assertEqual(set(visible_cases(actor).values_list("pk", flat=True)), {active.pk})
                self.client.force_login(actor)
                response = self.client.get(reverse("core:dashboard"))
                self.assertEqual(response.status_code, 200)
                self.assertEqual({item.pk for item in response.context["cases"]}, {active.pk})
                self.assertEqual(response.context["stats"], {"total": 1, "received": 0, "in_progress": 1, "awaiting_check": 0})
                self.assertEqual(self.client.get(reverse("core:case_detail", args=[own_deleted.pk])).status_code, 404)
        self.assertEqual(set(trashed_cases(self.manager).values_list("pk", flat=True)), {own_deleted.pk})
        self.assertEqual(set(trashed_cases(self.other_manager).values_list("pk", flat=True)), {foreign_deleted.pk})
        self.client.force_login(self.manager)
        response = self.client.get(reverse("core:trash"))
        self.assertContains(response, own_deleted.reference)
        self.assertNotContains(response, active.reference)
        self.assertNotContains(response, foreign_deleted.reference)

    def test_confirmation_get_is_read_only_and_http_delete_restore_preserves_workflow_state(self):
        case = self.in_progress_case()
        original = self.preserved_record(case)
        self.client.force_login(self.manager)
        before = self.state_record(case)
        self.assertEqual(self.client.get(reverse("core:case_delete", args=[case.pk])).status_code, 200)
        self.assertEqual(self.state_record(case), before)

        response = self.client.post(reverse("core:case_delete", args=[case.pk]), {
            "reason": self.deletion_reason, "version": case.version,
            "status": "verified_resolved", "token_hash": "spoofed-token",
        })
        self.assertRedirects(response, reverse("core:trash"), fetch_redirect_response=False)
        case.refresh_from_db()
        self.assertIsNotNone(case.deleted_at)
        self.assertEqual(self.preserved_record(case), original)
        response = self.client.post(reverse("core:case_restore", args=[case.pk]), {
            "version": case.version, "status": "verified_resolved", "facility": self.other_facility.pk,
        })
        self.assertRedirects(response, reverse("core:case_detail", args=[case.pk]), fetch_redirect_response=False)
        case.refresh_from_db()
        self.assertIsNone(case.deleted_at)
        self.assertEqual(self.preserved_record(case), original)

    def test_http_delete_restore_reject_missing_invalid_and_stale_form_values(self):
        case = self.assigned_case()
        self.client.force_login(self.manager)
        valid = {"reason": self.deletion_reason, "version": case.version}
        invalid_delete = [
            {"version": case.version}, {"reason": self.deletion_reason},
            *[{**valid, "reason": value} for value in ("", " " * 20, "ab", "x" * 501)],
            *[{**valid, "version": value} for value in ("", "invalid", 0, -1, case.version - 1)],
        ]
        for payload in invalid_delete:
            with self.subTest(operation="delete", payload=str(payload)[:100]):
                before = self.state_record(case)
                self.assertEqual(self.client.post(reverse("core:case_delete", args=[case.pk]), payload).status_code, 400)
                self.assertEqual(self.state_record(case), before)

        case = self.remove_case(case)
        for payload in [{}, *[{"version": value} for value in ("", "invalid", 0, -1, case.version - 1)]]:
            with self.subTest(operation="restore", payload=payload):
                before = self.state_record(case)
                self.assertEqual(self.client.post(reverse("core:case_restore", args=[case.pk]), payload).status_code, 400)
                self.assertEqual(self.state_record(case), before)

    def test_http_delete_restore_and_trash_require_authorization_and_facility_ownership(self):
        active = self.assigned_case()
        deleted = self.remove_case(self.assigned_case())
        before = (self.state_record(active), self.state_record(deleted))
        requests = (
            ("get", reverse("core:case_delete", args=[active.pk]), {}),
            ("post", reverse("core:case_delete", args=[active.pk]), {"reason": self.deletion_reason, "version": active.version}),
            ("post", reverse("core:case_restore", args=[deleted.pk]), {"version": deleted.version}),
            ("get", reverse("core:trash"), {}),
        )
        for actor in (None, self.worker, self.checker, self.no_profile_user):
            requester = Client()
            if actor is not None:
                requester.force_login(actor)
            for method, url, data in requests:
                with self.subTest(actor=getattr(actor, "username", "anonymous"), method=method, url=url):
                    response = getattr(requester, method)(url, data)
                    if actor is None:
                        self.assertEqual(response.status_code, 302)
                        self.assertTrue(response.url.startswith(reverse("core:staff_login")))
                    else:
                        self.assertEqual(response.status_code, 403)
        self.client.force_login(self.other_manager)
        for method, url, data in requests[:-1]:
            with self.subTest(actor="foreign_manager", method=method, url=url):
                self.assertEqual(getattr(self.client, method)(url, data).status_code, 404)
        self.assertEqual((self.state_record(active), self.state_record(deleted)), before)

    def test_csrf_and_http_methods_guard_delete_restore_and_trash(self):
        active, _ = self.make_case()
        deleted = self.remove_case(self.assigned_case())
        before = (self.state_record(active), self.state_record(deleted))
        strict_client = Client(enforce_csrf_checks=True)
        strict_client.force_login(self.manager)
        self.assertEqual(strict_client.post(reverse("core:case_delete", args=[active.pk]), {
            "reason": self.deletion_reason, "version": active.version,
        }).status_code, 403)
        self.assertEqual(strict_client.post(reverse("core:case_restore", args=[deleted.pk]), {
            "version": deleted.version,
        }).status_code, 403)
        self.client.force_login(self.manager)
        self.assertEqual(self.client.get(reverse("core:case_restore", args=[deleted.pk])).status_code, 405)
        self.assertEqual(self.client.post(reverse("core:trash"), {}).status_code, 405)
        self.assertEqual((self.state_record(active), self.state_record(deleted)), before)
