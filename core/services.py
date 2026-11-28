"""All case writes pass through these authorized, transactional transitions."""
import hashlib
import re
import secrets

from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from .demo_accounts import DEMO_USERNAMES, DEMO_FACILITY_NAME
from .models import ActionRecord, AuditEvent, Case, Location, StaffProfile, ReportPhoto

PUBLIC_EVENT_KINDS = ("received", "assigned", "started", "action_recorded", "awaiting_check")


def clean_text(value, label, *, minimum=0, maximum=2000):
    value = (value or "").strip()
    if len(value) < minimum:
        raise ValidationError(f"{label} perlu memuat setidaknya {minimum} karakter.")
    if len(value) > maximum:
        raise ValidationError(f"{label} maksimal {maximum} karakter.")
    return value


def _digest(code):
    normalized = re.sub(r"[\s-]", "", str(code)).upper()
    if normalized.startswith("AT"):
        normalized = normalized[2:]
    if not re.fullmatch(r"[0-9A-F]{32}", normalized):
        return None
    return hashlib.sha256(normalized.encode("ascii")).hexdigest()


def lookup_case(code):
    digest = _digest(code)
    if digest is None:
        return None
    return Case.objects.select_related("location", "facility").filter(token_hash=digest, deleted_at__isnull=True).first()


def get_profile(actor):
    if actor is None or not getattr(actor, "is_authenticated", False) or not actor.is_active:
        raise PermissionDenied("Akses petugas diperlukan.")
    try:
        profile = actor.staff_profile
    except StaffProfile.DoesNotExist:
        raise PermissionDenied("Akun ini belum memiliki akses fasilitas.")
    if actor.get_username() in DEMO_USERNAMES:
        if (not settings.AKSES_DEMO or not profile.facility.is_demo
                or profile.facility.name != DEMO_FACILITY_NAME
                or actor.is_staff or actor.is_superuser
                or actor.groups.exists() or actor.user_permissions.exists()):
            raise PermissionDenied("Akun demo hanya untuk fasilitas simulasi dalam mode demo.")
    return profile


def visible_cases(actor):
    profile = get_profile(actor)
    qs = Case.objects.select_related("location", "assignee", "checker", "facility").filter(facility=profile.facility, deleted_at__isnull=True)
    if profile.role == StaffProfile.Role.WORKER:
        return qs.filter(assignee=actor)
    if profile.role == StaffProfile.Role.CHECKER:
        return qs.filter(checker=actor)
    if profile.role == StaffProfile.Role.MANAGER:
        return qs
    raise PermissionDenied("Peran tidak dikenal.")


def trashed_cases(actor):
    profile = get_profile(actor)
    if profile.role != StaffProfile.Role.MANAGER:
        raise PermissionDenied("Hanya pengelola yang dapat mengakses Sampah.")
    return Case.objects.select_related("location", "assignee", "checker", "facility", "deleted_by").filter(
        facility=profile.facility, deleted_at__isnull=False
    ).order_by("-deleted_at", "-created_at")


def _authorized_case(actor, case_id, role, *, allow_deleted=False):
    profile = get_profile(actor)
    if profile.role != role:
        raise PermissionDenied("Peran ini tidak dapat melakukan tindakan tersebut.")
    case = Case.objects.select_for_update().select_related("location").get(pk=case_id)
    if case.facility_id != profile.facility_id:
        raise PermissionDenied("Kasus berada di luar fasilitas akun ini.")
    if role == StaffProfile.Role.WORKER and case.assignee_id != actor.pk:
        raise PermissionDenied("Kasus ini belum ditugaskan kepada Anda.")
    if case.deleted_at is not None and not allow_deleted:
        raise ValidationError("Laporan berada di Sampah. Pengelola perlu memulihkannya sebelum penanganan dilanjutkan.")
    return case


def _commit(case, expected_version, **fields):
    """Compare-and-swap also prevents stale updates on SQLite demo storage."""
    if case.version != expected_version:
        raise ValidationError("Laporan telah diperbarui. Muat ulang halaman sebelum melanjutkan.")
    affected = Case.objects.filter(pk=case.pk, version=expected_version).update(
        **fields, version=expected_version + 1, updated_at=timezone.now()
    )
    if affected != 1:
        raise ValidationError("Laporan telah diperbarui. Muat ulang halaman sebelum melanjutkan.")
    case.refresh_from_db()
    return case


@transaction.atomic
def create_case(location, description, *, photo=None):
    if not isinstance(location, Location) or not location.active:
        raise ValidationError("Pilih lokasi yang tersedia.")
    description = clean_text(description, "Deskripsi", minimum=10, maximum=3000)
    raw = secrets.token_hex(16).upper()
    code = "AT-" + "-".join(raw[i:i+8] for i in range(0, 32, 8))
    case = Case.objects.create(
        facility=location.facility, location=location, description=description,
        token_hash=_digest(code),
    )
    AuditEvent.objects.create(case=case, kind="received", label="Laporan diterima", public_note="Laporan tersimpan dan menunggu peninjauan pengelola.")
    if photo is not None:
        ReportPhoto.objects.create(case=case, content=photo)
    return case, code


@transaction.atomic
def assign_case(*, actor, case_id, assignee, checker, barrier_type, action_plan,
                blocker_note="", internal_note="", expected_version):
    case = _authorized_case(actor, case_id, StaffProfile.Role.MANAGER)
    if case.status not in (Case.Status.RECEIVED, Case.Status.ASSIGNED):
        raise ValidationError("Penugasan hanya dapat diperbarui sebelum penanganan dimulai.")
    for user, role in [(assignee, StaffProfile.Role.WORKER), (checker, StaffProfile.Role.CHECKER)]:
        profile = get_profile(user)
        if profile.facility_id != case.facility_id or profile.role != role:
            raise PermissionDenied("Petugas dan pemeriksa harus memiliki peran yang sesuai di fasilitas ini.")
    if assignee.pk == checker.pk:
        raise ValidationError("Petugas dan pemeriksa harus merupakan akun berbeda.")
    if barrier_type not in Case.BarrierType.values:
        raise ValidationError("Jenis hambatan tidak dikenal.")
    plan = clean_text(action_plan, "Rencana tindakan", minimum=10)
    blocker = clean_text(blocker_note, "Kendala", maximum=1000)
    private = clean_text(internal_note, "Catatan internal")
    case = _commit(case, expected_version, assignee=assignee, checker=checker,
                   barrier_type=barrier_type, action_plan=plan, blocker_note=blocker,
                   internal_note=private, status=Case.Status.ASSIGNED)
    AuditEvent.objects.create(case=case, actor=actor, kind="assigned", label="Petugas ditugaskan", public_note=plan)
    return case


@transaction.atomic
def start_case(*, actor, case_id, expected_version):
    case = _authorized_case(actor, case_id, StaffProfile.Role.WORKER)
    if case.status != Case.Status.ASSIGNED:
        raise ValidationError("Penanganan hanya dapat dimulai untuk kasus yang sudah ditugaskan.")
    case = _commit(case, expected_version, status=Case.Status.IN_PROGRESS)
    AuditEvent.objects.create(case=case, actor=actor, kind="started", label="Penanganan dimulai", public_note="Petugas mulai menangani hambatan sesuai rencana.")
    return case


@transaction.atomic
def record_action(*, actor, case_id, summary, remaining_blocker="", expected_version):
    case = _authorized_case(actor, case_id, StaffProfile.Role.WORKER)
    if case.status != Case.Status.IN_PROGRESS:
        raise ValidationError("Tindakan hanya dapat dicatat setelah penanganan dimulai.")
    summary = clean_text(summary, "Tindakan", minimum=10)
    blocker = clean_text(remaining_blocker, "Kendala tersisa", maximum=1000)
    case = _commit(case, expected_version, status=Case.Status.AWAITING_CHECK, blocker_note=blocker)
    ActionRecord.objects.create(case=case, actor=actor, summary=summary, remaining_blocker=blocker)
    AuditEvent.objects.create(case=case, actor=actor, kind="action_recorded", label="Tindakan dicatat", public_note=summary)
    AuditEvent.objects.create(case=case, actor=actor, kind="awaiting_check", label="Menunggu pemeriksaan", public_note="Tindakan telah dicatat. Hambatan belum dinyatakan selesai terverifikasi.")
    return case


@transaction.atomic
def delete_case(*, actor, case_id, reason, expected_version):
    """Remove a report from active use while retaining its complete history."""
    case = _authorized_case(actor, case_id, StaffProfile.Role.MANAGER)
    reason = clean_text(reason, "Alasan penghapusan", minimum=3, maximum=500)
    case = _commit(case, expected_version, deleted_at=timezone.now(), deleted_by=actor, deletion_reason=reason)
    AuditEvent.objects.create(
        case=case, actor=actor, kind="deleted", label="Laporan dipindahkan ke Sampah", internal_note=reason
    )
    return case


@transaction.atomic
def restore_case(*, actor, case_id, expected_version):
    """Restore the previous workflow state without resolving or recreating it."""
    case = _authorized_case(actor, case_id, StaffProfile.Role.MANAGER, allow_deleted=True)
    if case.deleted_at is None:
        raise ValidationError("Laporan sudah berada dalam daftar aktif.")
    case = _commit(case, expected_version, deleted_at=None, deleted_by=None, deletion_reason="")
    AuditEvent.objects.create(case=case, actor=actor, kind="restored", label="Laporan dipulihkan dari Sampah")
    return case


def public_snapshot(case):
    return {
        "reference": case.reference, "location_name": case.location.name,
        "description": case.description, "status": case.status,
        "status_label": case.status_label, "status_class": case.status_class,
        "action_plan": case.action_plan, "blocker_note": case.blocker_note,
        "created_at": case.created_at, "updated_at": case.updated_at,
        "stage": {"received": 1, "assigned": 2, "in_progress": 3, "awaiting_check": 4}[case.status],
    }
