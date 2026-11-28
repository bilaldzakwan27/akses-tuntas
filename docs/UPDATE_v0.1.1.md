# Pembaruan v0.1.1: memperjelas peran staf

## Yang berubah

- Pengelola membuka **Kelola laporan fasilitas**, pelaksana membuka **Tugas saya**, dan pemeriksa membuka **Antrean pemeriksaan**.
- Username dan peran aktif ditampilkan dengan jelas. Tombol **Keluar** mempunyai teks yang terlihat.
- Panduan kerja, ringkasan, dan label tautan kasus disesuaikan dengan peran.
- Pemeriksa mendapatkan penjelasan bahwa ia dapat membaca kasus yang ditunjuk dan bahwa pencatatan hasil belum tersedia.

Perubahan ini memperjelas antarmuka. Hak akses server, skema database, akun demo, dan batas alur tetap sama. PASS/FAIL/UNCERTAIN dan pengaitan kejadian berulang masih pekerjaan Final Day.

## Memperbarui instalasi yang sudah berjalan

1. Hentikan server lokal dengan `Ctrl+C`.
2. Ekstrak ZIP baru ke folder terpisah agar folder proyek lama tetap tersedia.
3. Salin folder `templates` dan `static` dari proyek baru ke proyek lama, mengganti file dengan nama sama. Jika sudah mengedit sendiri tampilan lama, simpan salinannya dahulu.
4. Salin `VERSION`, `README.md`, serta folder `docs` untuk memperbarui penanda versi dan panduan. Riwayat Git dalam `initial-history.bundle` tersedia bila diperlukan; jangan menimpa repositori kerja yang sudah mempunyai commit tim.
5. Jalankan kembali server dengan perintah yang biasa digunakan.
6. Muat ulang halaman. Jika tampilan lama masih muncul, gunakan `Ctrl+Shift+R`.

Folder `var`, `.venv`, dan berkas `.env` dari proyek lama tetap digunakan. Akun dan kata sandi tersimpan pada database lama; jangan mengganti atau menghapus database hanya untuk memperbarui tampilan. Pembaruan ini tidak membutuhkan migrasi maupun seed ulang.

## Cara melihat perbedaan

Pada data contoh awal, buka kasus **Pintu masuk utama** yang berstatus **Petugas ditugaskan**. Pengelola dapat mengatur penugasan sebelum penanganan dimulai. Pelaksana yang ditugaskan memperoleh tombol **Mulai penanganan**. Pemeriksa dapat membaca informasi kasus dengan penjelasan batas fitur pemeriksaan.

Untuk kasus **Lift lantai dasar** yang berstatus **Sedang ditangani**, pelaksana yang ditugaskan dapat mengisi **Catat tindakan**. Tahap kasus mungkin sudah berubah jika demo sebelumnya telah dijalankan; gunakan kasus dengan status yang sesuai.

Saat mencoba akun bergantian, klik **Keluar** lalu masuk lagi. Untuk dua sesi bersamaan, gunakan profil browser terpisah atau normal + incognito; membuka tab baru dalam profil yang sama tidak membuat sesi terpisah.
