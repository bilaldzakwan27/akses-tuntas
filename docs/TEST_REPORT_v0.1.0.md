# Catatan pengujian AksesTuntas v0.1.0

## Hasil aktual

Pengujian terakhir tercatat pada **27 November 2026, 07:16 WIB**. Lingkungan: Linux x86_64, Python 3.12.14, Django 5.2.19, dan SQLite. Hasil: **27 tes otomatis lulus**, exit code `0`, dan pemeriksaan sistem Django melaporkan nol masalah. Identitas baseline yang diuji adalah commit `6bc9aca12aed559b9de5fb20200a85974f065c68`. Catatan ini merupakan arsip hasil v0.1.0.

Perintah yang dijalankan dari akar proyek:

```bash
.venv/bin/python manage.py test core.tests --verbosity 2
```

Keluaran lengkap terdapat pada [evidence/test-output.txt](evidence/test-output.txt), dengan metadata lingkungan pada [evidence/test-metadata.json](evidence/test-metadata.json). Pesan 400, 403, 404, 405 dan traceback PermissionDenied dalam keluaran merupakan respons penolakan yang sengaja diuji. Kesimpulan lulus didasarkan pada hasil akhir test runner, bukan tidak adanya pesan penolakan.

## Cakupan tes otomatis

| Area | Yang diperiksa |
| --- | --- |
| Alur kerja | Laporan, penugasan, mulai pekerjaan, dan tindakan tersimpan sampai `awaiting_check`; audit tetap konsisten |
| Batas status | Tindakan tidak dapat melewati tahap mulai, mengulang pencatatan setelah menunggu pemeriksaan, atau menyelesaikan kasus secara sepihak |
| Peran dan fasilitas | Pengelola, pelaksana, pemeriksa, akun tanpa profil, akun nonaktif, dan fasilitas lain menerima akses yang sesuai |
| Permintaan lama | Versi kasus yang kedaluwarsa ditolak tanpa perubahan parsial |
| Privasi pelacakan | Catatan internal, hash kode, dan identitas staf tidak tampil pada snapshot publik; kode mentah tidak disimpan pada basis data/sesi |
| HTTP dan input | CSRF, penolakan mutasi lewat GET, batas panjang input, lokasi tidak sah, kode lacak salah, dan nonce non-ASCII |
| Pengiriman ulang | Pemakaian ulang nonce secara berurutan tidak membuat laporan duplikat |
| Data contoh | Menjalankan ulang seed mempertahankan kata sandi, data kerja, dan data yang tidak terkait |

Tes memakai basis data pengujian terpisah. Fixture autentikasi menggunakan hasher ringan khusus tes; konfigurasi aplikasi biasa tetap memakai hasher Django. Ini bukan pengukuran kekuatan kata sandi atau throughput autentikasi.

## Pemeriksaan browser yang benar-benar dilakukan

Pemeriksaan internal dilakukan pada browser desktop dengan server pratinjau lokal dan data sintetis:

1. Beranda dan formulir laporan dirender dan diperiksa secara visual.
2. Laporan sintetis baru dikirim melalui formulir dan tanda terima ditampilkan.
3. Tombol salin kode berubah menjadi konfirmasi `Tersalin`.
4. Kode dimasukkan melalui formulir pelacakan, lalu halaman status menampilkan laporan yang sesuai pada `/status/`, tanpa kode akses pada URL.
5. Tampilan formulir masuk petugas diperiksa tanpa melakukan login browser.

Alur petugas sampai `awaiting_check` diuji melalui Django HTTP test client dan tes layanan. Alur tersebut **belum diperiksa secara visual setelah login di browser**. Desain mempunyai aturan responsif, label formulir, skip link, fokus terlihat, dan dukungan reduced motion; pengujian visual perangkat seluler serta pengujian pembaca layar menyeluruh belum dilakukan. Catatan console yang terlihat pada pemeriksaan akhir berasal dari ekstensi browser; tidak dilakukan audit console aplikasi yang menyeluruh.

## Pemeriksaan setup

- Dependensi dalam `requirements.txt` berhasil dipasang pada lingkungan di atas.
- Migrasi dan seed demo berhasil dijalankan; seed ulang mempertahankan data yang sudah ada.
- Helper `scripts/setup_demo.py --skip-install` berhasil dijalankan pada virtual environment yang sudah terisi.
- `collectstatic --noinput` berhasil mengumpulkan dua berkas aset aplikasi.
- Langkah setup Windows/macOS disediakan sebagai panduan; belum dijalankan pada sistem tersebut.

## Batas kesimpulan

Hasil ini membuktikan perilaku perangkat lunak dalam skenario yang diuji. Belum dilakukan pengujian pengguna, wawancara, penelitian lapangan, atau pilot fasilitas nyata. Tidak ada angka percepatan perbaikan atau keberhasilan akses fisik yang dihasilkan dari tes ini.

PostgreSQL, Docker, deployment produksi, uji beban, konkurensi basis data produksi, dan audit keamanan independen belum diuji. Perlindungan nonce mencegah replay berurutan, tetapi belum menjamin deduplikasi dua permintaan yang tiba bersamaan. Pengujian pembanding WhatsApp/spreadsheet juga belum dijalankan.

PASS/FAIL/UNCERTAIN, penyelesaian terverifikasi, dan pengaitan kejadian berulang belum ada pada versi ini; lihat [FINAL_DAY_PLAN.md](FINAL_DAY_PLAN.md).
