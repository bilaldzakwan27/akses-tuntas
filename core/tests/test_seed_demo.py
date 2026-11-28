"""Bootstrap synchronizes only the public demo accounts, preserving work."""

from io import StringIO

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from core.demo_accounts import DEMO_ACCOUNTS, DEMO_PASSWORD

from core.models import ActionRecord, AuditEvent, Case, Facility, Location, StaffProfile


@override_settings(AKSES_DEMO=True, PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class SeedDemoSafetyTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_seed_rerun_preserves_working_records_and_unrelated_data(self):
        call_command("seed_demo", stdout=StringIO())
        self.assertTrue(Case.objects.exists())
        self.assertEqual(set(StaffProfile.objects.values_list("role", flat=True)), {"manager", "worker", "checker"})
        worker = StaffProfile.objects.get(role="worker").user
        changed_password = "Changed-test-password-not-for-demo-2026!"
        worker.set_password(changed_password)
        worker.save(update_fields=["password"])
        changed_hash = worker.password
        case = Case.objects.first()
        case.description = "Catatan pekerjaan yang diubah setelah demo dibuat."
        case.save(update_fields=["description"])
        unrelated_user = get_user_model().objects.create_user("unrelated_existing_user", password="Separate-test-password-2026!")
        Location.objects.create(facility=case.facility, name="Lokasi tambahan yang harus dipertahankan")
        case_snapshot = list(Case.objects.order_by("pk").values())
        counts = {model: model.objects.count() for model in (Facility, Location, StaffProfile, ActionRecord, AuditEvent, get_user_model())}

        repeated_output = StringIO()
        call_command("seed_demo", stdout=repeated_output)

        self.assertEqual(list(Case.objects.order_by("pk").values()), case_snapshot)
        for model, count in counts.items():
            self.assertEqual(model.objects.count(), count, model.__name__)
        worker.refresh_from_db()
        self.assertNotEqual(worker.password, changed_hash)
        self.assertTrue(worker.check_password(DEMO_PASSWORD))
        unrelated_user.refresh_from_db()
        self.assertTrue(unrelated_user.check_password("Separate-test-password-2026!"))
        self.assertTrue(get_user_model().objects.filter(pk=unrelated_user.pk).exists())
        self.assertNotIn(changed_password, repeated_output.getvalue())

    def test_fixed_credentials_are_visible_and_login_works_for_each_role(self):
        call_command("seed_demo", stdout=StringIO())
        url = reverse("core:staff_login")
        for account in DEMO_ACCOUNTS:
            client = Client()
            page = client.get(url)
            self.assertContains(page, account["username"])
            self.assertContains(page, account["password"])
            result = client.post(url, {"username": account["username"], "password": account["password"]})
            self.assertRedirects(result, reverse("core:dashboard"), fetch_redirect_response=False)
            self.assertEqual(client.get(reverse("core:dashboard")).status_code, 200)

    def test_credentials_only_preserves_cases_and_locations(self):
        call_command("seed_demo", stdout=StringIO())
        user = get_user_model().objects.get(username="demo_pengelola")
        user.set_password("Previous-local-password")
        user.save(update_fields=["password"])
        before = {model: list(model.objects.order_by("pk").values()) for model in (Case, Location, ActionRecord, AuditEvent)}
        call_command("seed_demo", "--credentials-only", stdout=StringIO())
        for model, rows in before.items():
            self.assertEqual(list(model.objects.order_by("pk").values()), rows)
        user.refresh_from_db()
        self.assertTrue(user.check_password(DEMO_PASSWORD))

    def test_conflicting_privileged_account_is_not_overwritten(self):
        user = get_user_model().objects.create_superuser("demo_petugas", password="Private-test-secret")
        before = user.password
        with self.assertRaises(CommandError):
            call_command("seed_demo", stdout=StringIO())
        user.refresh_from_db()
        self.assertEqual(user.password, before)
        self.assertFalse(Case.objects.exists())

    def test_demo_credentials_are_hidden_and_disabled_outside_demo_mode(self):
        call_command("seed_demo", stdout=StringIO())
        url = reverse("core:staff_login")
        with self.settings(AKSES_DEMO=False):
            page = self.client.get(url)
            self.assertNotContains(page, DEMO_PASSWORD)
            self.assertNotContains(page, "Akun demo siap pakai")
            result = self.client.post(url, {"username": "demo_pengelola", "password": DEMO_PASSWORD})
            self.assertEqual(result.status_code, 200)
            self.assertTrue(result.context["form"].non_field_errors())
            with self.assertRaises(CommandError):
                call_command("seed_demo", stdout=StringIO())
