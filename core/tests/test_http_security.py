"""Real Django request tests for visitor privacy and mutation boundaries."""

import json
from urllib.parse import urlsplit

from django.core import serializers
from django.test import Client
from django.urls import reverse

from core.models import ActionRecord, AuditEvent, Case

from .helpers import AksesTuntasTestCase


class HttpPrivacyAndMutationTests(AksesTuntasTestCase):
    def report_data(self, **changes):
        response = self.client.get(reverse("core:report"))
        self.assertEqual(response.status_code, 200)
        data = {
            "location": self.location.pk,
            "description": "Kursi menghalangi pintu masuk pada lokasi uji.",
            "submission_nonce": response.context["submission_nonce"],
        }
        data.update(changes)
        return data

    def test_report_and_private_tracking_round_trip_never_persist_the_raw_secret(self):
        response = self.client.post(reverse("core:report"), self.report_data())
        self.assertEqual(response.status_code, 201)
        code = response.context["tracking_code"]
        case = Case.objects.get()
        self.assertTrue(code)
        self.assertNotEqual(case.token_hash, code)
        self.assertNotIn(code, json.dumps(dict(self.client.session), default=str))
        persisted = serializers.serialize("json", [case, *AuditEvent.objects.all(), *ActionRecord.objects.all()])
        self.assertNotIn(code, persisted)
        normalized_secret = code.removeprefix("AT-").replace("-", "")
        self.assertNotIn(normalized_secret, persisted.upper())
        self.assertNotIn(normalized_secret, json.dumps(dict(self.client.session), default=str).upper())
        self.assertNotIn(code, response.wsgi_request.get_full_path())
        self.assertNotIn(code, response.get("Location", ""))

        returning_visitor = Client()
        tracked = returning_visitor.post(reverse("core:track"), {"code": code})
        self.assertRedirects(tracked, reverse("core:status"), fetch_redirect_response=False)
        self.assertEqual(urlsplit(tracked.url).query, "")
        self.assertNotIn(code, json.dumps(dict(returning_visitor.session), default=str))
        status = returning_visitor.get(tracked.url)
        self.assertEqual(status.status_code, 200)
        self.assertContains(status, case.reference)
        self.assertNotContains(status, code)

    def test_replayed_submission_nonce_does_not_duplicate_a_report(self):
        data = self.report_data()
        self.assertEqual(self.client.post(reverse("core:report"), data).status_code, 201)
        case = Case.objects.get()
        before = self.state_record(case)
        response = self.client.post(reverse("core:report"), data)
        self.assertRedirects(response, reverse("core:status"), fetch_redirect_response=False)
        self.assertEqual(Case.objects.count(), 1)
        self.assertEqual(self.state_record(case), before)

    def test_non_ascii_submission_nonce_is_rejected_without_creating_a_case(self):
        data = self.report_data(submission_nonce="é")
        response = self.client.post(reverse("core:report"), data)
        self.assertEqual(response.status_code, 400)
        self.assertTrue(response.context["form"].non_field_errors())
        self.assertEqual(Case.objects.count(), 0)
        self.assertEqual(AuditEvent.objects.count(), 0)

    def test_report_rejects_missing_short_oversized_inactive_and_foreign_inputs(self):
        invalid = [
            {"description": ""}, {"description": " " * 20}, {"description": "pendek"},
            {"description": "x" * 3001}, {"location": ""}, {"location": 99999999},
            {"location": self.inactive_location.pk}, {"location": self.other_location.pk},
        ]
        for changes in invalid:
            with self.subTest(changes=str(changes)[:80]):
                data = self.report_data(**changes)
                response = self.client.post(reverse("core:report"), data)
                self.assertEqual(response.status_code, 400)
                self.assertTrue(response.context["form"].errors)
                self.assertEqual(Case.objects.count(), 0)
                self.assertEqual(AuditEvent.objects.count(), 0)

    def test_unknown_tracking_codes_do_not_expose_case_details_or_grant_access(self):
        case, _ = self.make_case()
        for code in ("not-a-code", "AT-00000000-00000000-00000000-00000000", case.reference):
            with self.subTest(code=code):
                visitor = Client()
                response = visitor.post(reverse("core:track"), {"code": code})
                self.assertEqual(response.status_code, 400)
                self.assertTrue(response.context["form"].errors)
                self.assertNotContains(response, case.description, status_code=400)
                self.assertIsNone(visitor.session.get("tracked_case_id"))
                self.assertEqual(visitor.get(reverse("core:status")).status_code, 302)

    def test_public_status_never_renders_internal_notes_or_hashes(self):
        case, code = self.make_case()
        internal_note = "PRIVATE_SENTINEL_91f29d39_Do_not_disclose"
        case = self.assigned_case(case, internal_note=internal_note, blocker_note="Kendala publik untuk contoh uji.")
        self.client.post(reverse("core:track"), {"code": code})
        response = self.client.get(reverse("core:status"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, case.blocker_note)
        for secret in (internal_note, case.token_hash, code):
            self.assertNotContains(response, secret)
        self.assertNotIn("internal_note", response.context["public_case"])
        public_events = list(response.context["events"])
        self.assertNotIn(internal_note, str(public_events))

    def test_staff_http_workflow_ignores_spoofed_resolution_and_facility_fields(self):
        case, _ = self.make_case()
        original_hash = case.token_hash
        self.client.force_login(self.manager)
        response = self.client.post(reverse("core:assign", args=[case.pk]), {
            "assignee": self.worker.pk, "checker": self.checker.pk,
            "barrier_type": "temporary", "action_plan": "Pindahkan kursi dari jalur masuk uji.",
            "version": case.version, "status": "verified_resolved", "facility": self.other_facility.pk,
        })
        self.assertEqual(response.status_code, 302)
        case.refresh_from_db()
        self.assertEqual(case.status, "assigned")
        self.client.force_login(self.worker)
        self.assertEqual(self.client.post(reverse("core:start", args=[case.pk]), {"version": case.version, "status": "resolved"}).status_code, 302)
        case.refresh_from_db()
        self.assertEqual(case.status, "in_progress")
        response = self.client.post(reverse("core:action", args=[case.pk]), {
            "summary": "Kursi telah dipindahkan dari pintu masuk uji.",
            "remaining_blocker": "Menunggu pemeriksaan.", "version": case.version,
            "status": "verified_resolved", "check_outcome": "PASS", "token_hash": "attacker-chosen-value",
        })
        self.assertEqual(response.status_code, 302)
        case.refresh_from_db()
        self.assertEqual(case.status, "awaiting_check")
        self.assertEqual(case.facility_id, self.facility.pk)
        self.assertEqual(case.token_hash, original_hash)
        self.assertEqual(ActionRecord.objects.filter(case=case).count(), 1)

    def test_csrf_is_required_for_public_login_logout_and_staff_mutations(self):
        received, _ = self.make_case()
        assigned = self.assigned_case()
        in_progress = self.in_progress_case()
        cases_before = (Case.objects.count(), AuditEvent.objects.count(), ActionRecord.objects.count())
        endpoints = [
            ("core:report", None, None), ("core:track", None, None),
            ("core:staff_login", None, None), ("core:staff_logout", None, self.manager),
            ("core:assign", received, self.manager), ("core:start", assigned, self.worker),
            ("core:action", in_progress, self.worker),
        ]
        for name, case, actor in endpoints:
            with self.subTest(endpoint=name):
                client = Client(enforce_csrf_checks=True)
                if actor is not None:
                    client.force_login(actor)
                url = reverse(name, args=[case.pk] if case is not None else None)
                self.assertEqual(client.post(url, {}).status_code, 403)
        self.assertEqual((Case.objects.count(), AuditEvent.objects.count(), ActionRecord.objects.count()), cases_before)

    def test_get_requests_cannot_trigger_case_mutations_or_logout(self):
        case = self.in_progress_case()
        before = self.state_record(case)
        for name, actor in (("core:assign", self.manager), ("core:start", self.worker), ("core:action", self.worker)):
            self.client.force_login(actor)
            self.assertEqual(self.client.get(reverse(name, args=[case.pk])).status_code, 405)
        self.assertEqual(self.state_record(case), before)
        self.client.force_login(self.manager)
        self.assertEqual(self.client.get(reverse("core:staff_logout")).status_code, 405)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.manager.pk)

    def test_public_status_rejects_a_guessed_case_id_or_wrong_session_hash(self):
        case, _ = self.make_case()
        for grant in ({}, {"tracked_case_id": str(case.pk)}, {"tracked_case_id": str(case.pk), "tracked_token_hash": "incorrect-hash"}):
            with self.subTest(grant=grant):
                visitor = Client()
                session = visitor.session
                session.update(grant)
                session.save()
                response = visitor.get(reverse("core:status"))
                self.assertRedirects(response, reverse("core:track"), fetch_redirect_response=False)
                self.assertNotContains(response, case.description, status_code=302)

