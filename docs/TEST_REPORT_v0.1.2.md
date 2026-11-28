# Catatan pengujian AksesTuntas v0.1.2

Rilis ini menambahkan penjelasan fitur yang direncanakan melalui tautan, dialog informasi, dan halaman publik `/rencana/`. **Tidak ada fungsi bisnis baru untuk direktori, pendaftaran fasilitas, QR, pengelolaan area, hasil pemeriksaan, atau riwayat berulang.** Alur laporan yang sudah bekerja tetap berhenti pada `awaiting_check`. Pemeriksaan hasil dan riwayat hambatan berulang masih merupakan pekerjaan Final Day.

## Regresi otomatis

Pada **27 November 2026, 10:48 WIB (03:48 UTC)**, satu eksekusi suite regresi yang sudah ada menghasilkan **27 tes lulus**, kode keluar `0`, dan pemeriksaan sistem Django tanpa masalah. Lingkungan yang tercatat: Python **3.12.14**, Django **5.2.19**, dan **SQLite**.

```bash
.venv/bin/python manage.py test core.tests --verbosity 2
```

Suite mencakup batas peran dan fasilitas, CSRF, pelacakan privat dan kerahasiaan catatan, validasi input, replay nonce berurutan, transisi status, penolakan versi kedaluwarsa, serta perilaku seed. Tidak ada tes baru khusus detail label atau dialog pada rilis ini. Respons `Forbidden`, `Not Found`, dan `Method Not Allowed` pada log berasal dari skenario penolakan yang diuji; hasil akhir suite adalah `OK`.

Bukti mentah: [output tes v0.1.2](evidence/test-output-v0.1.2.txt) dan [metadata eksekusi v0.1.2](evidence/test-metadata-v0.1.2.json). Keduanya merupakan salinan persis dari hasil eksekusi, bukan hasil menjalankan ulang tes untuk laporan ini.

## Pemeriksaan HTTP halaman rencana

Pemeriksaan terpisah memakai **Django Client**, tanpa autentikasi atau pengiriman laporan. `GET /rencana/` menghasilkan `200`, sedangkan `POST /rencana/` menghasilkan `405` dengan `Allow: GET`. Respons GET mencatat cache privat dengan `no-store`. Katalog memuat **tujuh entri** dan bidangnya hanya berisi teks rencana publik. Pemeriksaan ini bukan login atau pengujian browser.

Bukti: [pemeriksaan HTTP v0.1.2](evidence/roadmap-http-check-v0.1.2.json).

## Observasi browser publik

Observasi berikut dicatat dari sesi browser; tabel ini **bukan suite otomatis**.

| Bagian | Hasil yang benar-benar diamati |
| --- | --- |
| Beranda | Dialog `facilities`, `facility-registration`, dan `facility-qr` membuka deskripsi rencana yang sesuai. Penutupan melalui kontrol **Tutup/Kembali** diamati. |
| Dialog fasilitas | **Escape** menutup dialog dan mengembalikan fokus ke tautan pemicunya. |
| Area lain pada `/lapor/` | Klik awal tidak menghasilkan perubahan tampilan. Setelah keadaan halaman diperiksa dan masalah dicatat, satu percobaan ulang melalui tautan yang sesuai berhasil membuka dialog `other-area`. Penyebab klik awal belum ditentukan. |
| Draf laporan | Pilihan **Jalur landai pintu utama** dan deskripsi sintetis tetap tersimpan di formulir setelah dialog ditutup dengan Escape. URL tetap `/lapor/` dan fokus kembali ke tautan pemicu. **Tidak ada laporan yang dikirim.** |
| Halaman rencana | Tujuh entri terlihat pada `/rencana/`. Tautan detail dari dialog menuju `/rencana/#facility-registration` dan memindahkan fokus ke bagian tersebut. |

Catatan terstruktur: [observasi browser manual v0.1.2](evidence/browser-observations-v0.1.2.json). Keberhasilan percobaan ulang tidak membuktikan bahwa klik awal selalu konsisten.

## Keadaan data sintetis

Perbandingan sebelum dan sesudah pemeriksaan dialog publik menunjukkan jumlah yang sama: **6 laporan, 1 tindakan, 13 peristiwa, 1 fasilitas, dan 5 lokasi**. Status, versi, serta `updated_at` laporan yang dibandingkan juga tidak berubah. Ini membuktikan batas data domain yang diperiksa; **bukan klaim bahwa tidak ada penulisan sesi atau data terkait CSRF**.

Bukti: [perbandingan keadaan domain v0.1.2](evidence/domain-state-check-v0.1.2.json).

## Batas bukti dan pekerjaan tersisa

- Interaksi ketujuh dialog belum semuanya diperiksa di browser. Mode JavaScript dinonaktifkan, keseluruhan perilaku perangkap fokus, dan seluruh kombinasi keyboard belum diverifikasi.
- Tidak dilakukan login staf melalui browser, QA visual seluler, atau audit pembaca layar untuk rilis ini. Bukti inspeksi HTML menurut peran pada rilis sebelumnya bukan bukti login staf melalui browser.
- Pengujian memakai data sintetis. Tidak ada wawancara, riset lapangan, uji pengguna, pilot fasilitas, atau pengukuran dampak; hasil teknis ini tidak membuktikan manfaat bagi pengguna nyata.
- Jalur PostgreSQL/Docker, hosting produksi, beban, konkurensi, dan audit keamanan independen belum diverifikasi. Tes nonce yang ada mencakup replay berurutan, bukan jaminan terhadap permintaan bersamaan.
- Hasil pemeriksa **PASS/FAIL/UNCERTAIN** beserta transisinya dan riwayat hambatan berulang belum diimplementasikan. Keduanya tetap dua tugas substantif Final Day.

## Riwayat bukti

[Catatan v0.1.1](TEST_REPORT_v0.1.1.md) menyimpan bukti regresi dan inspeksi HTML per peran sebelumnya. [Catatan v0.1.0](TEST_REPORT_v0.1.0.md) menyimpan pemeriksaan alur publik sebelumnya. Laporan ini tidak memperluas cakupan bukti tersebut secara otomatis ke fitur atau permukaan lain.
