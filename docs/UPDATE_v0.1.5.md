# Upgrade v0.1.5 — akun demo siap pakai

Demo lokal dengan data sintetis saja. Tidak ada perubahan skema baru dibanding v0.1.4. Jika dari v0.1.3 atau sebelumnya, migrasi foto dan dependensi Pillow masih diperlukan.

1. Hentikan server dan cadangkan seluruh proyek/database, termasuk `var/demo.sqlite3` jika memakai SQLite.
2. Ekstrak ZIP ke folder terpisah, salin `core`, `config`, `templates`, `static`, `scripts`, `docs`, `requirements.txt`, `README.md`, dan `VERSION` ke proyek lama. Pertahankan `.env`, `.venv`, dan `var` lama serta repositori tim. Pastikan `AKSES_DEMO=1` untuk demo lokal.
3. Di virtual environment lama, jalankan:

```sh
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo --credentials-only
python manage.py test
python manage.py runserver 127.0.0.1:8000
```

Jika sudah v0.1.4 dan dependensi terpasang, langkah pip dapat dilewati. Di Windows gunakan `.venv\Scripts\python.exe` jika belum mengaktifkan environment; di Linux/macOS gunakan `.venv/bin/python`.

Perintah `seed_demo --credentials-only` menyinkronkan tiga akun demo yang sesuai dengan profilnya (tanpa mengubah laporan atau lokasi), bukan reset manual untuk setiap akun. Password publik semuanya `AksesDemo2026!`. Jika terjadi konflik akun, perintah menolak perubahan; jangan timpa akun nyata. Instalasi baru cukup jalankan setup dari README.

Periksa login `/petugas/masuk/`: tiga kredensial terlihat, tombol Gunakan akun mengisi dua field tanpa mengirim formulir, klik Masuk dan pastikan peran benar, lalu Keluar dan coba akun lain. Mode non-demo harus menyembunyikan daftar dan menolak akses akun demo. Gunakan hanya data simulasi, localhost, dan jangan gunakan password publik ini untuk produksi. Tes integrasi belum dijalankan di lingkungan pembuatan; tim harus memverifikasi dan mencatat hasil nyata.
