"""Public, informational feature plans. These entries never enable case actions."""

PLANNED_FEATURES = [
    {
        "key": "facilities",
        "title": "Daftar fasilitas",
        "stage": "Pengembangan berikutnya",
        "description": "Memilih fasilitas berdasarkan nama, alamat, dan cabangnya, termasuk saat melaporkan hambatan setelah pulang dari lokasi.",
        "current_limit": "Demo ini menggunakan satu fasilitas simulasi. Pencarian dan pemilihan fasilitas lain belum tersedia.",
    },
    {
        "key": "facility-registration",
        "title": "Daftarkan fasilitas",
        "stage": "Pengembangan berikutnya",
        "description": "Pengelola mengajukan fasilitas untuk bergabung. Operator memeriksa identitas fasilitas dan kewenangan pengelola sebelum mengaktifkannya.",
        "current_limit": "Pendaftaran belum dibuka. Fasilitas dan akun demo disiapkan secara manual; penjelasan ini tidak membuat akun atau mengirim permohonan.",
    },
    {
        "key": "facility-qr",
        "title": "Tautan dan QR fasilitas",
        "stage": "Pengembangan berikutnya",
        "description": "Membuka halaman fasilitas yang tepat melalui tautan atau QR khusus gedung. Nama dan alamat fasilitas akan ditampilkan sebelum pelaporan.",
        "current_limit": "QR dan tautan khusus tiap fasilitas belum tersedia. QR nantinya menunjukkan tujuan laporan, bukan bukti kehadiran pelapor di lokasi.",
    },
    {
        "key": "area-management",
        "title": "Kelola area gedung",
        "stage": "Pengembangan berikutnya",
        "description": "Pengelola yang berwenang menambah, memperbarui, atau menonaktifkan area pelaporan sesuai kondisi fasilitasnya.",
        "current_limit": "Daftar area saat ini berasal dari konfigurasi demo. Penambahan dan perubahan area melalui dashboard belum tersedia.",
    },
    {
        "key": "other-area",
        "title": "Area yang belum tercantum",
        "stage": "Pengembangan berikutnya",
        "description": "Melaporkan hambatan dengan keterangan area atau patokan yang belum ada di daftar, lalu meminta pengelola mencocokkan lokasinya.",
        "current_limit": "Pelaporan area di luar daftar belum tersedia. Jika tidak ada area yang sesuai, laporan untuk area itu belum dapat dikirim. Membuka penjelasan ini tidak memilih atau membuat area baru.",
    },
    {
        "key": "checker-outcome",
        "title": "Catat hasil pemeriksaan",
        "stage": "Pekerjaan Final Day",
        "description": "Pemeriksa yang ditugaskan mencatat hasil PASS, FAIL, atau UNCERTAIN beserta waktu dan alasannya. Hasil yang sah menentukan tindak lanjut kasus.",
        "current_limit": "Pencatatan hasil belum tersedia. Alur demo berhenti pada Menunggu pemeriksaan; membuka penjelasan ini tidak mengubah status laporan.",
    },
    {
        "key": "recurrence",
        "title": "Riwayat kejadian berulang",
        "stage": "Pekerjaan Final Day",
        "description": "Menghubungkan kejadian baru dengan hambatan yang pernah terjadi, sambil mempertahankan catatan tindakan dan pemeriksaan sebelumnya.",
        "current_limit": "Aktivitas masing-masing laporan sudah dapat dilihat. Pengaitan antar kejadian belum tersedia; setiap laporan masih menjadi kasus terpisah.",
    },
]

PLANNED_FEATURE_CATALOG = {feature["key"]: feature for feature in PLANNED_FEATURES}
