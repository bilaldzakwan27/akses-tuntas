"""Synthetic fixtures shared by the invariant and HTTP security tests."""

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings

from core.models import ActionRecord, AuditEvent, Case, Facility, Location, StaffProfile
from core.services import assign_case, create_case, record_action, start_case


TEST_PASSWORD = "Local-test-password-only-2026!"


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class AksesTuntasTestCase(TestCase):
    @classmethod
    def make_staff(cls, username, facility, role):
        user = get_user_model().objects.create_user(username=username, password=TEST_PASSWORD)
        StaffProfile.objects.create(user=user, facility=facility, role=role)
        return user

    @classmethod
    def setUpTestData(cls):
        cls.facility = Facility.objects.create(name="Gedung Uji A", is_demo=True)
        cls.other_facility = Facility.objects.create(name="Gedung Uji B", is_demo=True)
        cls.location = Location.objects.create(facility=cls.facility, name="Pintu masuk uji")
        cls.other_location = Location.objects.create(facility=cls.other_facility, name="Lokasi fasilitas lain")
        cls.inactive_location = Location.objects.create(facility=cls.facility, name="Lokasi nonaktif", active=False)
        cls.manager = cls.make_staff("manager_a", cls.facility, "manager")
        cls.worker = cls.make_staff("worker_a", cls.facility, "worker")
        cls.second_worker = cls.make_staff("worker_a_second", cls.facility, "worker")
        cls.checker = cls.make_staff("checker_a", cls.facility, "checker")
        cls.second_checker = cls.make_staff("checker_a_second", cls.facility, "checker")
        cls.other_manager = cls.make_staff("manager_b", cls.other_facility, "manager")
        cls.other_worker = cls.make_staff("worker_b", cls.other_facility, "worker")
        cls.other_checker = cls.make_staff("checker_b", cls.other_facility, "checker")
        cls.no_profile_user = get_user_model().objects.create_user(username="no_staff_profile", password=TEST_PASSWORD)

    def setUp(self):
        cache.clear()

    def make_case(self, *, location=None, description="Jalur masuk terhalang kursi pada lokasi uji."):
        return create_case(location or self.location, description)

    def assignment_data(self, case, **changes):
        data = {
            "actor": self.manager,
            "case_id": case.pk,
            "assignee": self.worker,
            "checker": self.checker,
            "barrier_type": "temporary",
            "action_plan": "Pindahkan kursi dan periksa jalur masuk.",
            "blocker_note": "",
            "internal_note": "",
            "expected_version": case.version,
        }
        data.update(changes)
        return data

    def assigned_case(self, case=None, **changes):
        if case is None:
            case, _ = self.make_case()
        return assign_case(**self.assignment_data(case, **changes))

    def in_progress_case(self, case=None, **changes):
        case = self.assigned_case(case, **changes)
        return start_case(actor=case.assignee, case_id=case.pk, expected_version=case.version)

    def awaiting_case(self, case=None, **changes):
        case = self.in_progress_case(case, **changes)
        return record_action(
            actor=case.assignee,
            case_id=case.pk,
            summary="Kursi dipindahkan dari jalur masuk uji.",
            remaining_blocker="Perlu pemeriksaan petugas yang ditunjuk.",
            expected_version=case.version,
        )

    def state_record(self, case):
        return (
            Case.objects.filter(pk=case.pk).values().get(),
            ActionRecord.objects.filter(case=case).count(),
            AuditEvent.objects.filter(case=case).count(),
        )

    def assert_rejected_without_mutation(self, case, exception, operation):
        before = self.state_record(case)
        with self.assertRaises(exception):
            operation()
        self.assertEqual(self.state_record(case), before)

