import hashlib
import secrets

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.core.cache import cache
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Q
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST, require_http_methods

from .demo_accounts import DEMO_ACCOUNTS, DEMO_FACILITY_NAME
from .forms import ActionForm, AssignmentForm, CaseVersionForm, DeleteCaseForm, ReportForm, TrackForm
from .models import Case, Facility, Location, StaffProfile, ReportPhoto
from .services import (
    PUBLIC_EVENT_KINDS, assign_case, create_case, delete_case, get_profile, lookup_case,
    public_snapshot, record_action, restore_case, start_case, trashed_cases, visible_cases,
)


def _limit_key(request, purpose):
    # Do not trust client-supplied forwarding headers. Replace with an upstream
    # distributed limiter for a production deployment with multiple workers.
    fingerprint = hashlib.sha256(request.META.get("REMOTE_ADDR", "unknown").encode()).hexdigest()
    return f"akses:{purpose}:{fingerprint}"


def _hit_limit(request, purpose, limit, timeout=60):
    key = _limit_key(request, purpose)
    cache.add(key, 0, timeout)
    try:
        count = cache.incr(key)
    except ValueError:
        cache.set(key, 1, timeout)
        count = 1
    return count > limit


def _remember_case(request, case):
    request.session["tracked_case_id"] = str(case.pk)
    request.session["tracked_token_hash"] = case.token_hash


@require_GET
def home(request):
    facility = Facility.objects.order_by("pk").first()
    locations = Location.objects.filter(facility=facility, active=True)
    return render(request, "core/home.html", {"facility": facility, "locations": locations, "location_count": locations.count()})


@never_cache
@require_GET
def development_plan(request):
    """Explain planned features without accepting submissions or changing records."""
    return render(request, "core/development_plan.html")


@never_cache
@require_http_methods(["GET", "POST"])
def report(request):
    facility = Facility.objects.order_by("pk").first()
    form = ReportForm(request.POST if request.method == "POST" else None, request.FILES if request.method == "POST" else None, facility=facility)
    status_code = 200
    if request.method == "POST":
        nonce = str(request.POST.get("submission_nonce", ""))
        expected = request.session.get("_report_nonce", "")
        if not expected or not secrets.compare_digest(nonce.encode("utf-8"), expected.encode("utf-8")):
            if request.session.get("tracked_case_id"):
                return redirect("core:status")
            form.add_error(None, "Formulir kedaluwarsa. Muat ulang halaman lalu kirim kembali.")
            status_code = 400
        elif _hit_limit(request, "report", 12):
            form.add_error(None, "Terlalu banyak pengiriman. Tunggu satu menit lalu coba kembali.")
            status_code = 429
        elif form.is_valid():
            case, code = create_case(form.cleaned_data["location"], form.cleaned_data["description"], photo=form.cleaned_data["photo"])
            request.session.pop("_report_nonce", None)
            _remember_case(request, case)
            return render(request, "core/receipt.html", {"tracking_code": code, "public_case": public_snapshot(case), "facility": facility}, status=201)
        else:
            status_code = 400
    if not request.session.get("_report_nonce"):
        request.session["_report_nonce"] = secrets.token_urlsafe(24)
    return render(request, "core/report.html", {"form": form, "submission_nonce": request.session["_report_nonce"], "facility": facility}, status=status_code)


@never_cache
@require_http_methods(["GET", "POST"])
def track(request):
    form = TrackForm(request.POST if request.method == "POST" else None)
    status_code = 200
    if request.method == "POST":
        if _hit_limit(request, "track", 20):
            form.add_error(None, "Terlalu banyak percobaan. Tunggu satu menit lalu coba kembali.")
            status_code = 429
        elif form.is_valid():
            case = lookup_case(form.cleaned_data["code"])
            if case:
                _remember_case(request, case)
                return redirect("core:status")
            form.add_error("code", "Kode tidak ditemukan. Periksa kode pelacakan dan coba kembali.")
            status_code = 400
        else:
            status_code = 400
    return render(request, "core/track.html", {"form": form}, status=status_code)


@never_cache
@require_GET
def public_status(request):
    case_id = request.session.get("tracked_case_id")
    digest = request.session.get("tracked_token_hash")
    if not case_id or not digest:
        return redirect("core:track")
    case = Case.objects.select_related("location").filter(pk=case_id, token_hash=digest, deleted_at__isnull=True).first()
    if case is None:
        request.session.pop("tracked_case_id", None)
        request.session.pop("tracked_token_hash", None)
        return redirect("core:track")
    return render(request, "core/status.html", {
        "public_case": public_snapshot(case),
        "events": case.events.filter(kind__in=PUBLIC_EVENT_KINDS).values("label", "public_note", "created_at"),
    })


@method_decorator(never_cache, name="dispatch")
class StaffLoginView(LoginView):
    template_name = "core/login.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if settings.AKSES_DEMO:
            # Advertise only seeded, ordinary demo accounts, never real credentials.
            available = set(StaffProfile.objects.filter(
                facility__name=DEMO_FACILITY_NAME, facility__is_demo=True,
                user__is_active=True, user__is_staff=False, user__is_superuser=False,
                user__groups__isnull=True, user__user_permissions__isnull=True,
            ).values_list("user__username", "role"))
            context["demo_accounts"] = [account for account in DEMO_ACCOUNTS
                                        if (account["username"], account["role"]) in available]
        return context

    def post(self, request, *args, **kwargs):
        if cache.get(_limit_key(request, "login"), 0) >= 8:
            form = self.get_form()
            form.add_error(None, "Terlalu banyak percobaan masuk. Tunggu satu menit lalu coba kembali.")
            return self.render_to_response(self.get_context_data(form=form), status=429)
        return super().post(request, *args, **kwargs)

    def form_invalid(self, form):
        _hit_limit(self.request, "login", 8)
        return super().form_invalid(form)

    def form_valid(self, form):
        try:
            get_profile(form.get_user())
        except PermissionDenied:
            form.add_error(None, "Akun ini belum memiliki akses petugas fasilitas.")
            return self.form_invalid(form)
        cache.delete(_limit_key(self.request, "login"))
        return super().form_valid(form)


class StaffLogoutView(LogoutView):
    http_method_names = ["post", "options"]


@never_cache
@login_required
@require_GET
def dashboard(request):
    cases = visible_cases(request.user)
    profile = get_profile(request.user)
    stats = {
        "total": cases.count(), "received": cases.filter(status=Case.Status.RECEIVED).count(),
        "in_progress": cases.filter(status__in=[Case.Status.ASSIGNED, Case.Status.IN_PROGRESS]).count(),
        "awaiting_check": cases.filter(status=Case.Status.AWAITING_CHECK).count(),
    }
    q = request.GET.get("q", "").strip()[:100]
    status = request.GET.get("status", "")
    if q:
        ref = q.upper().removeprefix("AT-").replace("-", "")
        query = Q(description__icontains=q) | Q(location__name__icontains=q)
        if ref and all(c in "0123456789ABCDEF" for c in ref):
            query |= Q(id__icontains=ref)
        cases = cases.filter(query)
    if status in Case.Status.values:
        cases = cases.filter(status=status)
    else:
        status = ""
    return render(request, "core/dashboard.html", {
        "cases": cases[:100], "stats": stats, "q": q, "current_status": status,
        "status_choices": Case.Status.choices,
        "trash_count": trashed_cases(request.user).count() if profile.role == StaffProfile.Role.MANAGER else 0,
    })


def _detail_context(request, case, *, assignment_form=None, action_form=None):
    profile = get_profile(request.user)
    worker = profile.role == StaffProfile.Role.WORKER and case.assignee_id == request.user.pk
    return {
        "case": case, "events": case.events.select_related("actor"), "actions": case.actions.select_related("actor"),
        "assignment_form": assignment_form if assignment_form is not None else AssignmentForm(facility=profile.facility, case=case),
        "action_form": action_form if action_form is not None else ActionForm(initial={"version": case.version}),
        "can_assign": profile.role == StaffProfile.Role.MANAGER and case.status in [Case.Status.RECEIVED, Case.Status.ASSIGNED],
        "can_start": worker and case.status == Case.Status.ASSIGNED,
        "can_record_action": worker and case.status == Case.Status.IN_PROGRESS,
        "can_delete": profile.role == StaffProfile.Role.MANAGER,
        "has_photo": ReportPhoto.objects.filter(case=case).exists(),
    }


@never_cache
@login_required
@require_GET
def case_detail(request, pk):
    case = get_object_or_404(visible_cases(request.user), pk=pk)
    return render(request, "core/case_detail.html", _detail_context(request, case))


@never_cache
@login_required
@require_POST
def assign(request, pk):
    profile = get_profile(request.user)
    if profile.role != StaffProfile.Role.MANAGER:
        raise PermissionDenied
    case = get_object_or_404(visible_cases(request.user), pk=pk)
    form = AssignmentForm(request.POST, facility=profile.facility, case=case)
    if form.is_valid():
        values = form.cleaned_data.copy()
        values["expected_version"] = values.pop("version")
        try:
            assign_case(actor=request.user, case_id=case.pk, **values)
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            messages.success(request, "Penugasan dan rencana tindakan sudah tersimpan.")
            return redirect("core:case_detail", pk=case.pk)
    return render(request, "core/case_detail.html", _detail_context(request, case, assignment_form=form), status=400)


@never_cache
@login_required
@require_POST
def start(request, pk):
    case = get_object_or_404(visible_cases(request.user), pk=pk)
    try:
        version = int(request.POST.get("version", ""))
    except (TypeError, ValueError):
        messages.error(request, "Versi laporan tidak valid. Muat ulang halaman.")
        return render(request, "core/case_detail.html", _detail_context(request, case), status=400)
    try:
        start_case(actor=request.user, case_id=case.pk, expected_version=version)
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
        return render(request, "core/case_detail.html", _detail_context(request, case), status=400)
    messages.success(request, "Penanganan dimulai. Catat tindakan setelah pekerjaan dilakukan.")
    return redirect("core:case_detail", pk=case.pk)


@never_cache
@login_required
@require_POST
def action(request, pk):
    case = get_object_or_404(visible_cases(request.user), pk=pk)
    profile = get_profile(request.user)
    if profile.role != StaffProfile.Role.WORKER or case.assignee_id != request.user.pk:
        raise PermissionDenied
    form = ActionForm(request.POST)
    if form.is_valid():
        values = form.cleaned_data.copy()
        values["expected_version"] = values.pop("version")
        try:
            record_action(actor=request.user, case_id=case.pk, **values)
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            messages.success(request, "Tindakan tersimpan. Kasus menunggu pemeriksaan dan belum dinyatakan selesai.")
            return redirect("core:case_detail", pk=case.pk)
    return render(request, "core/case_detail.html", _detail_context(request, case, action_form=form), status=400)


def _trash_context(request):
    cases = trashed_cases(request.user)
    trash_count = cases.count()
    q = request.GET.get("q", "").strip()[:100]
    if q:
        ref = q.upper().removeprefix("AT-").replace("-", "")
        query = Q(description__icontains=q) | Q(location__name__icontains=q)
        if ref and all(c in "0123456789ABCDEF" for c in ref):
            query |= Q(id__icontains=ref)
        cases = cases.filter(query)
    return {"cases": cases[:100], "trash_count": trash_count, "q": q}


@never_cache
@login_required
@require_GET
def trash(request):
    return render(request, "core/trash.html", _trash_context(request))


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def case_delete(request, pk):
    if get_profile(request.user).role != StaffProfile.Role.MANAGER:
        raise PermissionDenied
    case = get_object_or_404(visible_cases(request.user), pk=pk)
    form = DeleteCaseForm(request.POST if request.method == "POST" else None, initial={"version": case.version})
    status_code = 200
    if request.method == "POST":
        status_code = 400
        if form.is_valid():
            try:
                delete_case(actor=request.user, case_id=case.pk, reason=form.cleaned_data["reason"], expected_version=form.cleaned_data["version"])
            except ValidationError as exc:
                form.add_error(None, exc)
            else:
                messages.success(request, f"Laporan {case.reference} dipindahkan ke Sampah. Pengelola dapat memulihkannya.")
                return redirect("core:trash")
    return render(request, "core/case_delete.html", {"case": case, "form": form}, status=status_code)


@never_cache
@login_required
@require_POST
def case_restore(request, pk):
    if get_profile(request.user).role != StaffProfile.Role.MANAGER:
        raise PermissionDenied
    case = get_object_or_404(trashed_cases(request.user), pk=pk)
    form = CaseVersionForm(request.POST)
    if form.is_valid():
        try:
            restore_case(actor=request.user, case_id=case.pk, expected_version=form.cleaned_data["version"])
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
        else:
            messages.success(request, f"Laporan {case.reference} dipulihkan. Status dan riwayat sebelumnya tetap digunakan.")
            return redirect("core:case_detail", pk=case.pk)
    else:
        messages.error(request, "Versi laporan tidak valid. Muat ulang Sampah sebelum memulihkan laporan.")
    return render(request, "core/trash.html", _trash_context(request), status=400)


@never_cache
@login_required
@require_GET
def case_photo(request, pk):
    case = get_object_or_404(visible_cases(request.user), pk=pk)
    photo = get_object_or_404(ReportPhoto, case=case)
    response = HttpResponse(bytes(photo.content), content_type="image/jpeg")
    response["Content-Disposition"] = 'inline; filename="foto-hambatan.jpg"'
    response["X-Content-Type-Options"] = "nosniff"
    return response
