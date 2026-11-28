# Pembaruan v0.1.2: penjelasan fitur yang direncanakan

## Yang ditambahkan

- Tautan berlabel **Direncanakan** pada konteks fitur yang belum tersedia.
- Modal informasi bersama dengan judul, tahap pengembangan, batas versi sekarang, dan tombol tutup.
- Halaman GET `/rencana/` sebagai ringkasan dan tujuan alternatif bila JavaScript/dialog tidak tersedia.
- Konteks fasilitas dan petunjuk area pada formulir diperjelas.

Fitur bisnis yang dijelaskan tetap belum tersedia: direktori beberapa fasilitas, pengajuan fasilitas, QR khusus gedung, pengelolaan area, pelaporan area di luar daftar, hasil pemeriksa, dan pengaitan kejadian berulang. Tidak ada perubahan skema database, peran, kredensial, atau aturan transisi kasus.

## Memperbarui proyek yang sudah dipakai

1. Hentikan server dengan `Ctrl+C`.
2. Ekstrak ZIP baru ke folder terpisah. Simpan salinan kode lama jika sudah melakukan perubahan sendiri.
3. Salin folder **`core`**, **`templates`**, dan **`static`** dari paket baru ke proyek lama, mengganti file yang sama dan menambahkan file baru. Berbeda dari v0.1.1, pembaruan ini juga memerlukan folder `core` karena ada katalog dan halaman rencana baru.
4. Salin `VERSION`, `README.md`, dan folder `docs` untuk memperbarui penanda versi serta panduan.
5. Jalankan kembali server, lalu muat ulang browser. Gunakan `Ctrl+Shift+R` jika aset lama masih terlihat.

Pertahankan folder `var`, `.venv`, dan berkas `.env` proyek lama. Akun, kata sandi, dan laporan tetap memakai database lama. Tidak diperlukan migrasi baru atau seed ulang. Riwayat Git paket tersedia dalam `initial-history.bundle`; jangan menimpa repositori tim yang sudah mempunyai commit sendiri.

## Yang perlu terlihat

- Beranda menampilkan rencana fasilitas dan tautan menuju ringkasan fitur.
- Modal menyatakan bahwa fitur belum aktif; tidak ada formulir palsu atau konfirmasi berhasil.
- Tautan informasi area tidak tercantum tidak menambah opsi dropdown, tidak memilih area lain, dan tidak mengirim laporan.
- Pemeriksa dan pengelola melihat tautan rencana yang sesuai konteks; klik tidak mengubah status atau menautkan kasus.
- Alur aktual tetap berakhir pada **Menunggu pemeriksaan**.
