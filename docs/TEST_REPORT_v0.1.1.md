# Catatan pengujian AksesTuntas v0.1.1

## Hasil aktual

Pada **27 November 2026, 09:48 WIB**, suite regresi yang ada dijalankan kembali setelah pembaruan antarmuka peran: **27 tes lulus**, exit code `0`, dan pemeriksaan sistem Django melaporkan nol masalah. Lingkungan: Python 3.12.14, Django 5.2.19, Linux x86_64, SQLite. Tidak ada perubahan layanan, autentikasi, skema, atau aturan hak akses pada pembaruan ini.

```bash
.venv/bin/python manage.py test core.tests --verbosity 2
```

Bukti lengkap: [keluaran tes](evidence/test-output-v0.1.1.txt) dan [metadata](evidence/test-metadata-v0.1.1.json). Respons penolakan dan traceback PermissionDenied di keluaran merupakan bagian dari skenario pengujian akses yang sengaja ditolak. Sesudah suite berjalan, penyebutan status pada teks panduan diselaraskan dengan nama status aktual, lalu dokumentasi diperbarui.

## Pemeriksaan hasil HTML per peran

Respons view Django diperiksa menggunakan RequestFactory dan akun demo sintetis pada database lokal. Ini pemeriksaan HTML hasil render, bukan login atau pemeriksaan visual melalui browser. Setiap dashboard merespons `200` dan memuat username akun aktif.

| Akun | Judul dashboard | Aksi pada kasus Ditugaskan | Aksi pada kasus Sedang ditangani |
| --- | --- | --- | --- |
| `demo_pengelola` | Kelola laporan fasilitas | Simpan penugasan | Membaca penanganan |
| `demo_petugas` | Tugas saya | Mulai penanganan | Simpan tindakan |
| `demo_pemeriksa` | Antrean pemeriksaan | Membaca bahan kasus | Membaca bahan kasus |

Pada `awaiting_check`, ketiga peran hanya membaca kasus; hasil pemeriksa belum diimplementasikan. Kontrol Keluar tersedia pada seluruh peran. Bukti observasi: [role-view-inspection-v0.1.1.json](evidence/role-view-inspection-v0.1.1.json).

## Cakupan dan batas

Suite yang ada mencakup alur sampai `awaiting_check`, pemisahan peran/fasilitas, input tidak sah, CSRF, penolakan mutasi melalui GET, permintaan versi lama, privasi pelacakan, replay nonce berurutan, serta seed yang aman dijalankan ulang. Tidak ditambahkan tes baru untuk sekadar mengulangi label antarmuka.

Pemeriksaan browser pengunjung yang pernah dilakukan berlaku untuk baseline v0.1.0; rinciannya di [arsip pengujian v0.1.0](TEST_REPORT_v0.1.0.md). Tampilan staf v0.1.1 belum diverifikasi secara visual melalui browser, perangkat seluler, atau pembaca layar menyeluruh.

Pengujian memakai data sintetis dan bersifat teknis/internal. Tidak dilakukan wawancara, penelitian lapangan, pilot fasilitas, atau pengukuran dampak akses fisik. PostgreSQL, Docker, produksi, beban, konkurensi produksi, dan audit keamanan independen belum diuji. Replay nonce berurutan teruji; permintaan simultan belum dijamin dideduplikasi.

PASS/FAIL/UNCERTAIN dan pengaitan kejadian berulang tetap pekerjaan [Final Day](FINAL_DAY_PLAN.md).
