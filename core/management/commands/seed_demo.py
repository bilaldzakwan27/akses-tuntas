from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from core.demo_accounts import DEMO_ACCOUNTS, DEMO_FACILITY_NAME
from core.models import Case, Facility, Location, StaffProfile
from core.services import assign_case, create_case, record_action, start_case


class Command(BaseCommand):
    help = "Siapkan fasilitas simulasi dan kredensial demo tetap tanpa menimpa laporan yang sudah ada."

    def add_arguments(self, parser):
        parser.add_argument("--credentials-only", action="store_true", help="Sinkronkan akun demo saja, tanpa menambah lokasi atau laporan.")

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.AKSES_DEMO:
            raise CommandError("seed_demo hanya dapat dijalankan ketika AKSES_DEMO=1.")
        facility, _ = Facility.objects.get_or_create(name=DEMO_FACILITY_NAME, defaults={"is_demo": True})
        if not facility.is_demo:
            raise CommandError("Nama fasilitas sudah digunakan oleh fasilitas non-demo. Tidak ada perubahan dilakukan.")
        users = {}
        User = get_user_model()
        for account in DEMO_ACCOUNTS:
            role, username = account["role"], account["username"]
            password = account["password"]
            user = User.objects.filter(username=username).first()
            if user is None:
                user = User.objects.create_user(username=username, password=password, first_name=account["first_name"], last_name="(simulasi)")
                StaffProfile.objects.create(user=user, facility=facility, role=role)
            else:
                profile = StaffProfile.objects.filter(user=user, facility=facility, role=role).first()
                if profile is None or user.is_superuser or user.is_staff or user.groups.exists() or user.user_permissions.exists() or not user.is_active:
                    raise CommandError(f"Akun {username} tidak cocok dengan akun demo biasa. Tidak ada akun ditimpa.")
                if not user.check_password(password):
                    user.set_password(password)
                    user.save(update_fields=["password"])
            users[role] = user

        if options["credentials_only"]:
            self.stdout.write(self.style.SUCCESS("Kredensial demo tetap siap. Laporan dan lokasi tidak diubah. Lihat halaman masuk petugas."))
            return

        locations = {}
        for key, name, description in [
            ("ramp", "Jalur landai pintu utama", "Sisi kiri pintu masuk utama."),
            ("entrance", "Pintu masuk utama", "Akses dari halaman menuju lobi."),
            ("lift", "Lift lantai dasar", "Di sebelah meja informasi."),
            ("toilet", "Toilet aksesibel", "Koridor timur lantai dasar."),
            ("counter", "Loket pelayanan", "Area pelayanan setelah lobi."),
        ]:
            locations[key], _ = Location.objects.get_or_create(facility=facility, name=name, defaults={"description": description})
        made = 0
        if not Case.objects.filter(facility=facility).exists():
            scenarios = [
                ("ramp", "Pot tanaman menghalangi jalur landai sehingga ruang lewat menjadi sempit.", "received"),
                ("counter", "Jalur menuju loket pelayanan terhalang kursi tunggu yang bergeser.", "received"),
                ("entrance", "Daun pintu masuk terasa sulit dibuka dari jalur landai.", "assigned"),
                ("lift", "Lift lantai dasar tidak dapat digunakan untuk menuju ruang layanan di lantai dua.", "in_progress"),
                ("toilet", "Kotak persediaan menghalangi ruang gerak di depan toilet aksesibel.", "awaiting_check"),
            ]
            for key, description, target in scenarios:
                case, _ = create_case(locations[key], description)
                made += 1
                if target != "received":
                    case = assign_case(
                        actor=users[StaffProfile.Role.MANAGER], case_id=case.pk,
                        assignee=users[StaffProfile.Role.WORKER], checker=users[StaffProfile.Role.CHECKER],
                        barrier_type=Case.BarrierType.STRUCTURAL if key in {"lift", "entrance"} else Case.BarrierType.TEMPORARY,
                        action_plan="Tinjau hambatan di lokasi, tentukan tindakan yang diperlukan, dan catat hasil pekerjaan.",
                        blocker_note="Koordinasi teknisi diperlukan." if key == "lift" else "",
                        internal_note="Contoh sintetis untuk latihan alur petugas.", expected_version=case.version,
                    )
                if target in {"in_progress", "awaiting_check"}:
                    case = start_case(actor=users[StaffProfile.Role.WORKER], case_id=case.pk, expected_version=case.version)
                if target == "awaiting_check":
                    record_action(actor=users[StaffProfile.Role.WORKER], case_id=case.pk, summary="Kotak persediaan dipindahkan dari depan pintu. Hasil penataan menunggu pemeriksaan.", expected_version=case.version)
        self.stdout.write(self.style.SUCCESS(f"Fasilitas simulasi siap. {made} contoh laporan baru dibuat."))
        self.stdout.write("Akun demo siap. Username dan kata sandi tetap tersedia pada halaman masuk petugas.")
        self.stdout.write("Gunakan hanya pada demo lokal dengan data sintetis.")
