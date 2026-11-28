# Pembaruan v0.1.3: Sampah laporan yang dapat dipulihkan

## Yang berubah

Pengelola dapat memindahkan laporan milik fasilitasnya ke **Sampah** melalui halaman konfirmasi dengan alasan wajib **3–500 karakter**, lalu memulihkannya. Seluruh status laporan mendukung tindakan ini; penghapusan tidak mengubah status menjadi selesai. Laporan di Sampah dikecualikan dari daftar dan statistik aktif staf serta pelacakan publik.

Pemulihan mempertahankan status sebelumnya, pelaksana/pemeriksa, tindakan, riwayat, dan kode pelacakan. Penghapusan mencatat pelaku, waktu, dan alasan wajib dalam audit privat. Pemulihan mencatat pelaku serta waktu tanpa kolom alasan pemulihan terpisah. Alasan penghapusan sebelumnya tetap disimpan pada `AuditEvent.internal_note` setelah pemulihan. Jika pengunjung membuka halaman status saat laporan berada di Sampah, sesi pelacakan sebelumnya dihapus; setelah pemulihan, kode yang sama perlu dimasukkan kembali melalui formulir pelacakan. Petugas pelaksana, pemeriksa, pengunjung, serta pengelola fasilitas lain tidak berhak melakukan kedua tindakan tersebut. Tidak ada penghapusan permanen, reset massal, atau penghapusan akun/fasilitas/lokasi.

**Pembaruan ini mengubah skema database:** menambahkan `Case.deleted_at`, `Case.deleted_by`, `Case.deletion_reason`, dan `AuditEvent.internal_note`. Menyalin kode saja tidak cukup; migrasi wajib dijalankan sebelum server dinyalakan kembali.

## Memperbarui instalasi yang sudah mempunyai data

1. **Hentikan server dan proses lain yang memakai database.** Untuk server pengembangan yang berjalan di terminal, tekan `Ctrl+C`.
2. **Cadangkan database sebelum menyalin kode atau menjalankan migrasi.** Pada konfigurasi SQLite bawaan, database berada di `var/demo.sqlite3`. Salin seluruh folder `var` ke lokasi backup di luar proyek ketika semua proses sudah berhenti; folder ini juga menyimpan rahasia lokal yang perlu dipertahankan. Simpan salinan `.env` jika ada dan kode lama, terutama jika tim telah mengubahnya. Pastikan backup tersedia dan dapat dibaca sebelum melanjutkan. Jika memakai PostgreSQL, buat backup database yang konsisten dengan alat PostgreSQL; menyalin `var` tidak mencadangkan database PostgreSQL.
3. Ekstrak paket v0.1.3 ke folder terpisah. Salin folder **`core`**, **`templates`**, dan **`static`** ke proyek lama, mengganti berkas yang sama dan menambahkan berkas baru. Sertakan seluruh isi `core/migrations` dari paket karena berisi migrasi baru.
4. Salin **`VERSION`**, **`README.md`**, dan folder **`docs`** untuk memperbarui versi dan panduan. **Pertahankan `var`, `.venv`, dan `.env` milik instalasi lama**; jangan menimpanya dengan berkas dari paket lain. Akun, kata sandi, dan laporan tetap memakai database yang sudah ada.
5. Dari folder proyek lama yang berisi `manage.py`, jalankan migrasi menggunakan virtual environment yang sudah dipakai. Perintah per platform tersedia di bawah. Jika migrasi gagal, simpan pesan kesalahan dan jangan melanjutkan ke server atau seed; periksa penyebabnya dengan backup tetap tersimpan.
6. Setelah migrasi berhasil, jalankan pemeriksaan konfigurasi, nyalakan kembali server, lalu muat ulang browser. Gunakan `Ctrl+Shift+R` jika aset lama masih terlihat.

**Jangan jalankan `seed_demo` atau `scripts/setup_demo.py` untuk pembaruan ini.** Keduanya merupakan jalur penyiapan demo baru; pembaruan menggunakan data dan kredensial lama. Jangan mengganti database lama dengan database baru atau menghapusnya untuk mengatasi kesalahan migrasi. Riwayat paket tersedia dalam `initial-history.bundle`; pertahankan repositori tim yang sudah mempunyai commit sendiri.

### Linux/macOS: environment lama

```bash
source .venv/bin/activate
python manage.py migrate
python manage.py check
python manage.py runserver 127.0.0.1:8000
```

### Windows PowerShell: environment lama

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Perintah Windows memakai interpreter virtual environment secara langsung; aktivasi PowerShell tidak diperlukan. Jalankan setiap perintah setelah perintah sebelumnya berhasil. Untuk instalasi PostgreSQL atau Docker, gunakan konfigurasi database lama dan proses migrasi pada environment yang sesuai. Jalur tersebut belum diverifikasi dalam paket ini.

## Instalasi baru

Cara instalasi baru pada [README](../README.md) tetap berlaku: buat environment, pasang dependensi, jalankan `migrate`, lalu `seed_demo` dan server. Helper `python scripts/setup_demo.py` tetap dapat digunakan untuk instalasi baru. Kata sandi acak akun baru hanya dicetak pada konsol lokal.

## Memeriksa hasil pembaruan

Gunakan laporan sintetis dan [panduan demo](DEMO_GUIDE.md). Periksa bahwa pengelola memiliki akses Sampah; pemindahan memerlukan konfirmasi dan alasan; laporan tidak masuk antrean aktif maupun pelacakan saat berada di Sampah; dan pemulihan mengembalikan akses dengan kode lama tanpa kehilangan penugasan, tindakan, atau status sebelumnya. Audit penghapusan/pemulihan harus tetap privat.

Daftar ini adalah hasil yang diharapkan, bukan klaim pengujian telah lulus. Bukti aktual dan versi yang dicakup berada pada [catatan pengujian](TEST_REPORT.md). Tidak dilakukan wawancara, penelitian lapangan, pilot fasilitas, atau pengukuran dampak.

## Batas progres yang tetap berlaku

Dialog **Direncanakan** dan halaman `/rencana/` tetap hanya menjelaskan fitur mendatang. Direktori, pendaftaran fasilitas, tautan/QR fasilitas, pengelolaan area, dan pelaporan area di luar daftar belum menjadi fungsi bisnis. Hasil pemeriksa PASS/FAIL/UNCERTAIN dan riwayat hambatan berulang tetap dua pekerjaan substantif Final Day. Alur penanganan aktual masih berakhir pada **Menunggu pemeriksaan**; fitur Sampah tidak merupakan pemeriksaan atau penyelesaian kasus.
