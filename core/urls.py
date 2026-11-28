from django.urls import path
from . import views

app_name = "core"
urlpatterns = [
    path("", views.home, name="home"),
    path("rencana/", views.development_plan, name="development_plan"),
    path("lapor/", views.report, name="report"),
    path("lacak/", views.track, name="track"),
    path("status/", views.public_status, name="status"),
    path("petugas/masuk/", views.StaffLoginView.as_view(), name="staff_login"),
    path("petugas/keluar/", views.StaffLogoutView.as_view(), name="staff_logout"),
    path("petugas/", views.dashboard, name="dashboard"),
    path("petugas/sampah/", views.trash, name="trash"),
    path("petugas/laporan/<uuid:pk>/", views.case_detail, name="case_detail"),
    path("petugas/laporan/<uuid:pk>/foto/", views.case_photo, name="case_photo"),
    path("petugas/laporan/<uuid:pk>/hapus/", views.case_delete, name="case_delete"),
    path("petugas/laporan/<uuid:pk>/pulihkan/", views.case_restore, name="case_restore"),
    path("petugas/laporan/<uuid:pk>/tugaskan/", views.assign, name="assign"),
    path("petugas/laporan/<uuid:pk>/mulai/", views.start, name="start"),
    path("petugas/laporan/<uuid:pk>/tindakan/", views.action, name="action"),
]
