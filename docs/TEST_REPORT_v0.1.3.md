# Catatan pengujian AksesTuntas v0.1.3

Rilis ini menambahkan **Sampah laporan dan pemulihan oleh pengelola fasilitas**. Penghapusan memerlukan konfirmasi dan alasan 3–500 karakter; laporan tetap tersimpan dan dapat dipulihkan. Tindakan ini tidak menyelesaikan kasus. Alur penanganan tetap berakhir pada `awaiting_check`; hasil pemeriksa dan riwayat hambatan berulang tetap pekerjaan Final Day.

## Hasil pengujian otomatis

Pada **27 November 2026, 11:09 WIB (04:09 UTC)**, eksekusi pertama suite lengkap menghasilkan **39 tes lulus**: 27 tes regresi yang sudah ada dan 12 tes baru mengenai Sampah. Kode keluar `0`; pemeriksaan sistem Django tidak menemukan masalah. Waktu tes tercatat **0,922 detik** dan waktu proses keseluruhan **1,502758 detik**. Lingkungan: Python **3.12.14**, Django **5.2.19**, **SQLite**.

```bash
.venv/bin/python manage.py test core.tests --verbosity 2
```

Pengujian menggunakan database tes dan data sintetis. Bukti mentah disalin persis dari eksekusi: [output tes v0.1.3](evidence/test-output-v0.1.3.txt) dan [metadata v0.1.3](evidence/test-metadata-v0.1.3.json). Tidak dilakukan eksekusi ulang untuk menulis laporan ini. Respons penolakan dan traceback `PermissionDenied` dalam log merupakan bagian dari skenario negatif yang diuji; hasil akhir suite adalah `OK`.

## Cakupan Sampah yang diverifikasi

Tes meliputi layanan domain serta integrasi HTTP Django, bukan pengoperasian browser oleh pengguna.

| Aspek | Bukti yang dicakup tes |
| --- | --- |
| Konfirmasi dan tindakan | GET konfirmasi tidak mengubah data; POST penghapusan dan pemulihan bekerja sesuai izin dan menjaga status penanganan |
| Hak akses | Hanya pengelola aktif pada fasilitas pemilik laporan yang dapat menghapus, memulihkan, atau membaca Sampah; peran lain dan akses lintas fasilitas ditolak |
| Validasi dan integritas | Alasan tidak valid, versi tidak valid/kedaluwarsa, dan pengulangan tindakan ditolak tanpa perubahan parsial; laporan di Sampah menolak penulisan alur penanganan |
| Batas HTTP | CSRF dan metode HTTP membatasi perubahan data |
| Daftar aktif dan privasi | Laporan di Sampah dikeluarkan dari tampilan aktif dan pelacakan; riwayat publik setelah pemulihan tidak membocorkan audit privat atau catatan internal |
| Data yang dipertahankan | Status, penugasan, tindakan, riwayat, dan identitas kode pelacakan tetap ada setelah penghapusan serta pemulihan |
| Sesi pelacakan | Akses status laporan yang berada di Sampah menghapus sesi pelacakan sebelumnya; setelah pemulihan, pengunjung dapat memasukkan kembali kode yang sama |

Penghapusan mencatat pelaku, waktu, serta alasan wajib dalam audit privat. Pemulihan mencatat pelaku dan waktu tanpa kolom alasan terpisah. Alasan penghapusan sebelumnya tetap disimpan dalam `AuditEvent.internal_note` setelah pemulihan. Tidak ada penghapusan permanen atau reset massal.

## Migrasi instalasi SQLite yang sudah ada

Sebelum migrasi, database lokal dicadangkan menggunakan API backup SQLite. Migrasi **`core.0002_report_trash`** berhasil diterapkan pada database tersebut. Pemeriksaan setelah migrasi menandai data domain lama tidak berubah, dengan jumlah berikut:

| Data | Jumlah tetap |
| --- | ---: |
| Laporan | 6 |
| Tindakan | 1 |
| Peristiwa audit | 13 |
| Fasilitas | 1 |
| Lokasi | 5 |
| Akun | 3 |

Semua laporan lama tetap aktif dan kolom catatan audit yang baru bernilai kosong. Pemeriksaan migrasi ini **tidak menghapus atau memulihkan laporan yang sudah ada**. Bukti: [pemeriksaan migrasi v0.1.3](evidence/migration-check-v0.1.3.json). Hasil ini terbatas pada pembaruan SQLite lokal; bukan verifikasi PostgreSQL, Docker, atau prosedur pemulihan backup.

Pengguna instalasi lama tetap perlu membuat backup sendiri sebelum mengikuti [panduan pembaruan v0.1.3](UPDATE_v0.1.3.md). Pengujian migrasi lokal ini tidak menggantikan backup database pengguna.

## Batas bukti

- Verifikasi rilis ini menggunakan integrasi HTTP Django, pengujian layanan, dan peninjauan source. **Tidak dilakukan QA browser baru, login staf melalui browser, atau verifikasi visual/screenshot UI v0.1.3.** Tes HTTP tidak membuktikan tata letak, kemudahan penggunaan, atau perilaku interaksi browser.
- Tampilan seluler, pembaca layar, seluruh perilaku keyboard, dan mode JavaScript dinonaktifkan belum diaudit. Observasi browser v0.1.2 hanya merupakan bukti versi sebelumnya.
- PostgreSQL/Docker, hosting produksi, beban, konkurensi, serta audit keamanan independen belum diverifikasi. Tes replay nonce berurutan tidak menjamin perilaku permintaan bersamaan.
- Seluruh data dan skenario bersifat sintetis. Tidak ada wawancara, penelitian lapangan, uji pengguna, pilot fasilitas, atau pengukuran dampak. Hasil teknis tidak membuktikan perbaikan aksesibilitas fisik atau manfaat pengguna nyata.
- Hasil pemeriksa **PASS/FAIL/UNCERTAIN** dan riwayat hambatan berulang belum diimplementasikan. Dialog fitur rencana tetap bersifat informasi.

## Riwayat bukti

Arsip [v0.1.2](TEST_REPORT_v0.1.2.md) memuat bukti dialog publik dan halaman rencana pada versi tersebut. Arsip [v0.1.1](TEST_REPORT_v0.1.1.md) memuat inspeksi HTML per peran; arsip [v0.1.0](TEST_REPORT_v0.1.0.md) memuat pemeriksaan alur publik sebelumnya. Cakupan bukti lama tidak otomatis berlaku untuk UI atau fungsi baru.
