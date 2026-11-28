from django import forms
from django.contrib.auth import get_user_model

from .models import Case, Facility, Location, StaffProfile
from .photos import normalize_photo


class ReportForm(forms.Form):
    location = forms.ModelChoiceField(
        queryset=Location.objects.none(), label="Area hambatan",
        empty_label="Pilih area tempat hambatan ditemukan",
        help_text="Pilih area tempat hambatan ditemukan. Jelaskan letak tepatnya pada deskripsi.",
    )
    description = forms.CharField(
        label="Ceritakan hambatannya", min_length=10, max_length=3000,
        widget=forms.Textarea(attrs={"rows": 5, "placeholder": "Contoh: ada pot besar yang menghalangi jalur landai di pintu utama.", "data-counter": "3000"}),
        help_text="Jelaskan apa yang menghambat akses. Hindari nama, nomor telepon, atau informasi medis.",
    )

    photo = forms.FileField(
        label="Foto hambatan", required=False,
        widget=forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}),
        help_text="JPG, PNG, atau WebP, maksimal 5 MB dan 16 megapiksel. Hindari wajah dan dokumen pribadi. Anda tetap bisa melapor tanpa foto.",
    )

    def clean_photo(self):
        upload = self.cleaned_data.get("photo")
        if not upload:
            return None
        if len(self.files.getlist(self.add_prefix("photo"))) != 1:
            raise forms.ValidationError("Pilih hanya satu foto.")
        try:
            return normalize_photo(upload)
        except ValueError as exc:
            raise forms.ValidationError(str(exc)) from exc

    def __init__(self, *args, facility=None, **kwargs):
        super().__init__(*args, **kwargs)
        facility = facility or Facility.objects.order_by("pk").first()
        self.fields["location"].queryset = Location.objects.filter(facility=facility, active=True)


class TrackForm(forms.Form):
    code = forms.CharField(
        label="Kode pelacakan privat", max_length=80,
        widget=forms.TextInput(attrs={"placeholder": "AT-XXXXXXXX-XXXXXXXX-XXXXXXXX-XXXXXXXX", "autocomplete": "off", "spellcheck": "false", "autocapitalize": "characters"}),
        help_text="Gunakan kode yang diterima setelah mengirim laporan. Kode ini berbeda dari nomor laporan.",
    )


class StaffChoice(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return obj.get_full_name() or obj.username


class AssignmentForm(forms.Form):
    assignee = StaffChoice(queryset=get_user_model().objects.none(), label="Petugas penanganan", empty_label="Pilih petugas")
    checker = StaffChoice(queryset=get_user_model().objects.none(), label="Pemeriksa yang ditunjuk", empty_label="Pilih pemeriksa")
    barrier_type = forms.ChoiceField(choices=Case.BarrierType.choices, label="Jenis hambatan")
    action_plan = forms.CharField(label="Rencana tindakan", min_length=10, max_length=2000, widget=forms.Textarea(attrs={"rows": 3}), help_text="Ditampilkan kepada pelapor. Tulis langkah yang realistis dan dapat dipahami.")
    blocker_note = forms.CharField(label="Kendala saat ini", required=False, max_length=1000, widget=forms.Textarea(attrs={"rows": 2}), help_text="Opsional. Ditampilkan kepada pelapor, misalnya menunggu suku cadang.")
    internal_note = forms.CharField(label="Catatan internal petugas", required=False, max_length=2000, widget=forms.Textarea(attrs={"rows": 2}), help_text="Hanya terlihat oleh petugas yang berhak. Jangan isi data pribadi yang tidak diperlukan.")
    version = forms.IntegerField(min_value=1, widget=forms.HiddenInput)

    def __init__(self, *args, facility, case=None, **kwargs):
        super().__init__(*args, **kwargs)
        users = get_user_model().objects.filter(is_active=True, staff_profile__facility=facility).order_by("first_name", "username")
        self.fields["assignee"].queryset = users.filter(staff_profile__role=StaffProfile.Role.WORKER)
        self.fields["checker"].queryset = users.filter(staff_profile__role=StaffProfile.Role.CHECKER)
        if case and not self.is_bound:
            self.initial.update({
                "assignee": case.assignee_id, "checker": case.checker_id,
                "barrier_type": case.barrier_type, "action_plan": case.action_plan,
                "blocker_note": case.blocker_note, "internal_note": case.internal_note,
                "version": case.version,
            })


class ActionForm(forms.Form):
    summary = forms.CharField(label="Tindakan yang sudah dilakukan", min_length=10, max_length=2000, widget=forms.Textarea(attrs={"rows": 4}), help_text="Ceritakan tindakan nyata. Catatan ini akan terlihat oleh pelapor.")
    remaining_blocker = forms.CharField(label="Kendala yang masih tersisa", required=False, max_length=1000, widget=forms.Textarea(attrs={"rows": 2}), help_text="Opsional. Biarkan kosong jika tidak ada kendala yang diketahui; pemeriksaan tetap diperlukan.")
    version = forms.IntegerField(min_value=1, widget=forms.HiddenInput)


class CaseVersionForm(forms.Form):
    version = forms.IntegerField(min_value=1, widget=forms.HiddenInput)


class DeleteCaseForm(CaseVersionForm):
    reason = forms.CharField(
        label="Alasan penghapusan", min_length=3, max_length=500,
        widget=forms.Textarea(attrs={"rows": 3, "placeholder": "Contoh: laporan duplikat atau data uji yang tidak diperlukan."}),
        help_text="Wajib diisi. Alasan disimpan dalam riwayat internal dan tidak ditampilkan kepada pelapor.",
    )
