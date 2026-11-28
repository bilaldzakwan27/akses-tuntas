import uuid

from django.conf import settings
from django.db import models


class Facility(models.Model):
    name = models.CharField(max_length=160, unique=True)
    is_demo = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Location(models.Model):
    facility = models.ForeignKey(Facility, on_delete=models.PROTECT, related_name="locations")
    name = models.CharField(max_length=160)
    description = models.CharField(max_length=300, blank=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["facility", "name"], name="unique_facility_location")]

    def __str__(self):
        return self.name


class StaffProfile(models.Model):
    class Role(models.TextChoices):
        MANAGER = "manager", "Pengelola"
        WORKER = "worker", "Petugas perbaikan"
        CHECKER = "checker", "Pemeriksa"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="staff_profile")
    facility = models.ForeignKey(Facility, on_delete=models.PROTECT)
    role = models.CharField(max_length=16, choices=Role.choices)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} — {self.get_role_display()}"


class Case(models.Model):
    class Status(models.TextChoices):
        RECEIVED = "received", "Laporan diterima"
        ASSIGNED = "assigned", "Petugas ditugaskan"
        IN_PROGRESS = "in_progress", "Sedang ditangani"
        AWAITING_CHECK = "awaiting_check", "Menunggu pemeriksaan"

    class BarrierType(models.TextChoices):
        UNKNOWN = "unknown", "Perlu ditinjau"
        TEMPORARY = "temporary", "Hambatan sementara"
        STRUCTURAL = "structural", "Perbaikan struktural"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    facility = models.ForeignKey(Facility, on_delete=models.PROTECT, related_name="cases")
    location = models.ForeignKey(Location, on_delete=models.PROTECT, related_name="cases")
    description = models.TextField(max_length=3000)
    barrier_type = models.CharField(max_length=16, choices=BarrierType.choices, default=BarrierType.UNKNOWN)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RECEIVED)
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="assigned_cases")
    checker = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="checking_cases")
    action_plan = models.TextField(max_length=2000, blank=True)
    blocker_note = models.TextField(max_length=1000, blank=True)
    internal_note = models.TextField(max_length=2000, blank=True)
    deleted_at = models.DateTimeField(null=True, blank=True, db_index=True)
    deleted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name="deleted_cases")
    deletion_reason = models.TextField(max_length=500, blank=True)
    token_hash = models.CharField(max_length=64, unique=True, editable=False)
    version = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["facility", "status", "created_at"])]
        constraints = [models.CheckConstraint(condition=models.Q(status__in=["received", "assigned", "in_progress", "awaiting_check"]), name="valid_prototype_case_state")]

    @property
    def reference(self):
        return f"AT-{self.pk.hex[:8].upper()}"

    @property
    def status_label(self):
        return self.get_status_display()

    @property
    def status_class(self):
        return self.status.replace("_", "-")

    @property
    def barrier_type_label(self):
        return self.get_barrier_type_display()

    def __str__(self):
        return f"{self.reference}: {self.location.name}"


class ActionRecord(models.Model):
    case = models.ForeignKey(Case, on_delete=models.PROTECT, related_name="actions")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    summary = models.TextField(max_length=2000)
    remaining_blocker = models.TextField(max_length=1000, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]


class AuditEvent(models.Model):
    case = models.ForeignKey(Case, on_delete=models.PROTECT, related_name="events")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True)
    kind = models.CharField(max_length=30)
    label = models.CharField(max_length=120)
    public_note = models.TextField(max_length=3000, blank=True)
    internal_note = models.TextField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "pk"]


class ReportPhoto(models.Model):
    """Private, normalized JPEG stored transactionally with its report."""
    case = models.OneToOneField(Case, on_delete=models.CASCADE, related_name="photo")
    content = models.BinaryField(editable=False)
