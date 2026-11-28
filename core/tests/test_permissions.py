"""Authorization is enforced by services and by scoped HTTP reads/writes."""

from django.core.exceptions import PermissionDenied, ValidationError
from django.urls import reverse

from core.models import Case
from core.services import assign_case, record_action, start_case

from .helpers import AksesTuntasTestCase


class RoleAndFacilityPermissionTests(AksesTuntasTestCase):
    def test_only_an_active_same_facility_manager_can_assign(self):
        case, _ = self.make_case()
        inactive_manager = self.make_staff("inactive_manager", self.facility, "manager")
        inactive_manager.is_active = False
        inactive_manager.save(update_fields=["is_active"])
        for actor in (self.worker, self.checker, self.no_profile_user, self.other_manager, inactive_manager):
            with self.subTest(actor=actor.username):
                self.assert_rejected_without_mutation(case, PermissionDenied, lambda: assign_case(**self.assignment_data(case, actor=actor)))

    def test_assignments_reject_foreign_facility_wrong_role_and_inactive_targets(self):
        case, _ = self.make_case()
        selections = [
            {"assignee": self.other_worker},
            {"checker": self.other_checker},
            {"assignee": self.checker},
            {"checker": self.worker},
            {"assignee": self.no_profile_user},
        ]
        for changes in selections:
            with self.subTest(changes=changes):
                self.assert_rejected_without_mutation(case, (PermissionDenied, ValidationError), lambda: assign_case(**self.assignment_data(case, **changes)))
        self.worker.is_active = False
        self.worker.save(update_fields=["is_active"])
        self.assert_rejected_without_mutation(case, PermissionDenied, lambda: assign_case(**self.assignment_data(case)))

    def test_only_the_active_assigned_worker_can_start(self):
        case = self.assigned_case()
        for actor in (self.manager, self.checker, self.second_worker, self.other_worker, self.no_profile_user):
            with self.subTest(actor=actor.username):
                self.assert_rejected_without_mutation(case, PermissionDenied, lambda: start_case(actor=actor, case_id=case.pk, expected_version=case.version))
        self.worker.is_active = False
        self.worker.save(update_fields=["is_active"])
        self.assert_rejected_without_mutation(case, PermissionDenied, lambda: start_case(actor=self.worker, case_id=case.pk, expected_version=case.version))

    def test_only_the_active_assigned_worker_can_record_action(self):
        case = self.in_progress_case()
        for actor in (self.manager, self.checker, self.second_worker, self.other_worker, self.no_profile_user):
            with self.subTest(actor=actor.username):
                self.assert_rejected_without_mutation(case, PermissionDenied, lambda: record_action(
                    actor=actor, case_id=case.pk, summary="Tindakan tanpa hak tidak boleh dicatat.", expected_version=case.version,
                ))
        self.worker.is_active = False
        self.worker.save(update_fields=["is_active"])
        self.assert_rejected_without_mutation(case, PermissionDenied, lambda: record_action(
            actor=self.worker, case_id=case.pk, summary="Akun nonaktif tidak boleh mencatat tindakan.", expected_version=case.version,
        ))

    def test_manager_dashboard_detail_and_writes_are_scoped_to_the_facility(self):
        first, _ = self.make_case()
        second = self.assigned_case()
        foreign, _ = self.make_case(location=self.other_location)
        self.client.force_login(self.manager)
        response = self.client.get(reverse("core:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual({case.pk for case in response.context["cases"]}, {first.pk, second.pk})
        self.assertEqual(response.context["stats"]["total"], 2)
        self.assertEqual(self.client.get(reverse("core:case_detail", args=[foreign.pk])).status_code, 404)
        before = self.state_record(foreign)
        response = self.client.post(reverse("core:assign", args=[foreign.pk]), {
            "assignee": self.worker.pk, "checker": self.checker.pk,
            "barrier_type": "temporary", "action_plan": "Perubahan lintas fasilitas harus ditolak.", "version": foreign.version,
        })
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.state_record(foreign), before)

    def test_worker_cannot_read_or_start_other_workers_unassigned_or_foreign_cases(self):
        own = self.assigned_case()
        other = self.assigned_case(assignee=self.second_worker)
        unassigned, _ = self.make_case()
        foreign, _ = self.make_case(location=self.other_location)
        self.client.force_login(self.worker)
        response = self.client.get(reverse("core:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual({case.pk for case in response.context["cases"]}, {own.pk})
        self.assertEqual(self.client.get(reverse("core:case_detail", args=[own.pk])).status_code, 200)
        for hidden in (other, unassigned, foreign):
            with self.subTest(case=hidden.pk):
                self.assertEqual(self.client.get(reverse("core:case_detail", args=[hidden.pk])).status_code, 404)
                before = self.state_record(hidden)
                self.assertEqual(self.client.post(reverse("core:start", args=[hidden.pk]), {"version": hidden.version}).status_code, 404)
                self.assertEqual(self.state_record(hidden), before)

    def test_checker_reads_only_designated_cases_and_has_no_transition_controls(self):
        own = self.awaiting_case()
        other = self.assigned_case(checker=self.second_checker)
        foreign, _ = self.make_case(location=self.other_location)
        self.client.force_login(self.checker)
        response = self.client.get(reverse("core:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual({case.pk for case in response.context["cases"]}, {own.pk})
        response = self.client.get(reverse("core:case_detail", args=[own.pk]))
        self.assertEqual(response.status_code, 200)
        for permission in ("can_assign", "can_start", "can_record_action"):
            self.assertFalse(response.context[permission])
        for hidden in (other, foreign):
            self.assertEqual(self.client.get(reverse("core:case_detail", args=[hidden.pk])).status_code, 404)

    def test_anonymous_and_profileless_accounts_cannot_access_staff_cases(self):
        case, _ = self.make_case()
        for url in (reverse("core:dashboard"), reverse("core:case_detail", args=[case.pk])):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertTrue(response.url.startswith(reverse("core:staff_login")))
        before = self.state_record(case)
        response = self.client.post(reverse("core:assign", args=[case.pk]), {"version": case.version})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.state_record(case), before)
        self.client.force_login(self.no_profile_user)
        for url in (reverse("core:dashboard"), reverse("core:case_detail", args=[case.pk])):
            self.assertIn(self.client.get(url).status_code, (403, 404))

